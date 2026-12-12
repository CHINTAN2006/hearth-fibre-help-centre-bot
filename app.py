import streamlit as st
from answer_bot import HelpCentreBot
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Hearth Fibre Help Centre", page_icon="💬", layout="centered")
st.title("💬 Hearth Fibre Help Centre")
st.caption("Answers are grounded in the supplied help-centre articles. Unsupported questions are flagged.")

@st.cache_resource
def get_bot():
    return HelpCentreBot()

bot = get_bot()
if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("sources"):
            st.caption("Sources: " + "; ".join(item["sources"]))

prompt = st.chat_input("Ask about plans, billing, Wi-Fi, complaints...")
if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    result = bot.ask(prompt)
    reply = result["answer"]
    if result["articles"]:
        reply += "\n\n**Sources:** " + "; ".join(result["articles"])
    else:
        reply += "\n\n**Sources:** None — no supporting article found."
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        st.markdown(reply)
    st.session_state.history.append({
        "role": "assistant", "content": reply, "sources": result["articles"]
    })

st.divider()
st.subheader("Evaluation set")
answers_path = Path(__file__).resolve().parent / "answers.csv"
if answers_path.exists():
    df = pd.read_csv(answers_path).fillna("")
    answered = (df["article_ids"].str.len() > 0).sum()
    st.metric("Questions with article-backed answers", int(answered))
    st.metric("Questions without article support", int(len(df) - answered))
    with st.expander("View all 60 evaluated answers"):
        st.dataframe(df, use_container_width=True, hide_index=True)
