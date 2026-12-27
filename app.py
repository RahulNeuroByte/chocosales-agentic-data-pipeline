import uuid
import pandas as pd
import requests
import streamlit as st
from src.report import load_frames, top, html_report
 
API = "http://127.0.0.1:8000"
st.set_page_config(page_title="Cadberry ChocoSales Insights", page_icon="🍫", layout="wide")
st.title("Cadberry ChocoSales Insights")
state = st.session_state
state.setdefault("thread", str(uuid.uuid4()))
state.setdefault("chat", [])
state.setdefault("approval", None)
 
def call(path, body):
    try:
        with st.spinner("Agents are working..."):
            reply = requests.post(f"{API}/{path}", json={"thread_id": state.thread, **body}, timeout=300)
        reply.raise_for_status()
        result = reply.json()
    except requests.RequestException as error:
        result = {"answer": f"API error: {error}"}
    state.approval = result.get("approval")
    if not state.approval:
        state.chat.append({"role": "assistant", **result})
 
page = st.sidebar.radio("Menu", ["Assistant", "Dashboard", "Report"])
if st.sidebar.button("New conversation"):
    state.clear()
    st.rerun()
 
if page != "Assistant":
    try:
        sales, stock, bad = load_frames()
    except FileNotFoundError:
        st.info("No data yet. Run: python main.py")
        st.stop()
    if page == "Report":
        report = html_report(sales, stock, bad)
        st.download_button("Download report", report, "sales_report.html", "text/html")
        st.html(report)
        st.stop()
    regions = st.sidebar.multiselect("Region", sorted(sales.region.unique()))
    if regions:
        sales = sales[sales.region.isin(regions)]
    cards = st.columns(4)
    cards[0].metric("Net revenue (INR)", f"{sales.net_amount.sum():,.0f}")
    cards[1].metric("Profit (INR)", f"{sales.profit.sum():,.0f}")
    cards[2].metric("Transactions", f"{len(sales):,}")
    cards[3].metric("Pending (INR)", f"{sales[sales.payment_status == 'Pending'].net_amount.sum():,.0f}")
    left, right = st.columns(2)
    left.subheader("Monthly revenue")
    left.line_chart(sales.groupby(sales.sales_date.dt.strftime("%Y-%m")).net_amount.sum())
    right.subheader("Top products")
    right.bar_chart(top(sales, "product_name"))
    left.subheader("Revenue by city")
    left.bar_chart(top(sales, "city"))
    right.subheader("Stock status (all regions)")
    right.bar_chart(stock.stock_status.value_counts())
    st.stop()
 
picked = None
if not state.chat:
    st.subheader("Hello! What would you like to find out today?")
    ideas = ["How is business doing?", "Which products should we push?", "Any stock risks?"]
    for column, idea in zip(st.columns(3), ideas):
        if column.button(idea):
            picked = idea
 
question = st.chat_input("Ask me anything about the data") or picked
if question:
    state.chat.append({"role": "user", "answer": question})
    call("chat", {"question": question})
 
for message in state.chat:
    with st.chat_message(message["role"]):
        st.markdown(message["answer"])
        df = pd.DataFrame(message.get("rows") or [])
        if not df.empty:
            with st.expander("Data"):
                st.dataframe(df)
            if message.get("agent") == "analytics" and df.shape[1] > 1 and len(df) > 1:
                values = pd.to_numeric(df.iloc[:, 1], errors="coerce")
                st.bar_chart(pd.Series(values.values, index=df.iloc[:, 0]))
 
if state.approval:
    st.warning(state.approval)
    for column, label, value in zip(st.columns(2), ["Approve", "Reject"], [True, False]):
        if column.button(label):
            call("approve", {"approved": value})
            st.rerun()