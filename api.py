from fastapi import FastAPI, HTTPException
from langgraph.types import Command
from pydantic import BaseModel
from src.agents.graph import graph

app = FastAPI(title="Cadbury Agents")

class Chat(BaseModel):
    thread_id: str
    question: str

class Approval(BaseModel):
    thread_id: str
    approved: bool

def run(payload, thread_id):
    try:
        result = graph.invoke(payload, {"configurable": {"thread_id": thread_id}})
    except Exception as error:
        raise HTTPException(500, str(error))
    if "__interrupt__" in result:
        return {"approval": result["__interrupt__"][0].value}
    return {k: result.get(k) for k in ["agent", "answer", "rows"]}

@app.post("/chat")
def chat(body: Chat):
    return run({"question": body.question}, body.thread_id)

@app.post("/approve")
def approve(body: Approval):
    return run(Command(resume=body.approved), body.thread_id)
