"""Analytics dashboard — usage stats and charts."""
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from chatbot.analytics import get_stats, reset

st.set_page_config(page_title="Analytics · College Chatbot", page_icon="📊", layout="wide")

st.title("📊 Analytics Dashboard")
st.caption("Usage statistics for the college chatbot.")

stats = get_stats()

c1, c2, c3 = st.columns(3)
c1.metric("Total Queries", stats["total_queries"])
c2.metric("Documents Indexed", stats["total_documents"])
c3.metric("Avg Response Time (s)", stats["avg_response_time"])

st.divider()

# Daily usage
queries = stats["queries"]
if queries:
    df = pd.DataFrame(queries)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["date"] = df["timestamp"].dt.date
    daily = df.groupby("date").size().reset_index(name="queries")

    st.subheader("📈 Daily Usage")
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.bar(daily["date"].astype(str), daily["queries"], color="#6366f1")
    ax.set_xlabel("Date")
    ax.set_ylabel("Queries")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    st.pyplot(fig)

    st.subheader("⚡ Response Time (s)")
    fig2, ax2 = plt.subplots(figsize=(8, 3))
    ax2.plot(df["timestamp"], df["elapsed"], marker="o", color="#ec4899")
    ax2.set_xlabel("Time")
    ax2.set_ylabel("Seconds")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    st.pyplot(fig2)

    st.subheader("🔥 Top Questions")
    top_df = pd.DataFrame(stats["top_questions"], columns=["Question", "Count"])
    st.dataframe(top_df, use_container_width=True)

    st.subheader("📜 Recent Queries")
    st.dataframe(df.tail(20)[["timestamp", "question", "confidence", "elapsed"]],
                 use_container_width=True)
else:
    st.info("No queries logged yet. Start chatting to see analytics.")

st.divider()
if st.button("🧹 Reset Analytics"):
    reset()
    st.success("Analytics cleared.")
    st.rerun()
