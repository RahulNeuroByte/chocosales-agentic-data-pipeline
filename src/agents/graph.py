from typing import Annotated, Literal, TypedDict
from pydantic import BaseModel
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from .llm import get_llm
from .db import schema, run_query
 
def keep(old, new):
    """Reducer: append items, or clear the list when new is None."""
    return [] if new is None else (old or []) + new
 
class State(TypedDict):
    question: str
    agent: str
    task: str
    answer: str
    rows: list
    findings: Annotated[list, keep]  # work done in this turn
    history: Annotated[list, keep]   # conversation memory
 
class Plan(BaseModel):
    agent: Literal["query", "analytics", "load", "respond"]
    task: str
 
def context(state):
    past = "\n".join((state.get("history") or [])[-10:])
    done = "\n".join(f"[{f['agent']}] {f['task']}\n{f['data']}" for f in state.get("findings") or [])
    return f"Conversation:\n{past}\nWork so far:\n{done}\nUser: {state['question']}"
 
def supervisor(state):
    findings = state.get("findings") or []
    if len(findings) >= 3 or any(f["agent"] == "load" for f in findings):
        return {"agent": "respond"}
    reply = get_llm().invoke(
        "Choose the next step for a sales data team. Reply as: agent | full standalone task\n"
        "Agents: query (records, numbers), analytics (performance, trends, reasons), "
        "load (only if asked to load or refresh), respond (greetings, general talk, "
        "or enough work is done).\n"
        "If the question is about the business and no work is done yet, "
        "choose query or analytics.\n" + context(state)).content
    agent, _, task = reply.strip().partition("|")
    agent = agent.strip().lower()
    if agent not in ["query", "analytics", "load", "respond"]:
        agent = "analytics"
    return {"agent": agent, "task": task.strip() or state["question"]}
 
def sql_work(state, agent, hint):
    llm = get_llm()
    prompt = (f"Write one MySQL SELECT (no WITH clause). Return SQL only.\nTables:\n{schema()}\n"
              "Text values are Title Case (Paid, Pending, Low Stock, Out Of Stock); payment mode "
              "UPI is upper case. Sales figures are in consolidated_sales.\n"
              f"{hint}\nTask: {state['task']}")
    error = ""
    for _ in range(2):  # second try lets the agent fix its own SQL
        sql = llm.invoke(prompt + error).content
        try:
            df = run_query(sql)
            return {"findings": [{"agent": agent, "task": state["task"],
                                  "data": df.head(50).to_csv(index=False),
                                  "rows": df.astype(str).to_dict("records")}]}
        except Exception as exc:
            error = f"\nPrevious SQL: {sql}\nError: {exc}\nFix it."
    return {"findings": [{"agent": agent, "task": state["task"], "data": "Query failed", "rows": []}]}
 
def query_agent(state):
    return sql_work(state, "query", "Fetch exactly what is asked, at most 200 rows.")
 
def analytics_agent(state):
    return sql_work(state, "analytics", "Aggregate. Label column first, main metric second.")
 
def load_agent(state):
    # keep interrupt() first: the node restarts from the top on resume
    if interrupt("This replaces the database tables with a fresh ETL run. Approve?"):
        from main import run
        run(load_db=True)
        result = "ETL finished and data loaded."
    else:
        result = "Load cancelled by the user."
    return {"findings": [{"agent": "load", "task": "load", "data": result, "rows": []}]}
 
def responder(state):
    answer = get_llm().invoke(
        "You are a warm, sharp sales analyst having a live chat. Greet back naturally when greeted. "
        "Match length and layout to the question: one line for a fact, short bullets or a table for "
        "comparisons, a headed summary for reports. Do not reuse the openings or sentence patterns "
        "of your earlier replies. Offer a next step only when it is useful. Amounts are in INR. "
        "Take company data only from 'Work so far'; never invent figures.\n" + context(state)).content
    findings = state.get("findings") or []
    last = findings[-1] if findings else {"agent": "chat", "rows": []}
    return {"answer": answer, "agent": last["agent"], "rows": last["rows"], "findings": None,
            "history": [f"User: {state['question']}", f"Assistant: {answer}"]}
 
builder = StateGraph(State)
builder.add_node("supervisor", supervisor)
builder.add_node("query", query_agent)
builder.add_node("analytics", analytics_agent)
builder.add_node("load", load_agent)
builder.add_node("respond", responder)
builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", lambda s: s["agent"],
                              ["query", "analytics", "load", "respond"])
for node in ["query", "analytics", "load"]:
    builder.add_edge(node, "supervisor")
builder.add_edge("respond", END)
graph = builder.compile(checkpointer=MemorySaver())