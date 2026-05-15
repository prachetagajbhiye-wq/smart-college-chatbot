"""Admin page — manage uploaded documents and FAISS index."""
import os
import streamlit as st
from chatbot.utils import ensure_dirs, list_data_files
from chatbot.loader import load_documents_from_dir
from chatbot.splitter import split_documents
from chatbot.vectorstore import create_vectorstore, save_vectorstore, load_vectorstore

st.set_page_config(page_title="Admin · College Chatbot", page_icon="🛠️", layout="wide")
ensure_dirs()

st.title("🛠️ Admin Dashboard")
st.caption("Manage knowledge base documents and FAISS index.")

st.subheader("📁 Documents in `data/`")
files = list_data_files()
if not files:
    st.info("No documents found. Upload some from the main app.")
else:
    for f in files:
        c1, c2, c3 = st.columns([6, 2, 2])
        c1.markdown(f"**{f}**")
        size = os.path.getsize(os.path.join("data", f)) / 1024
        c2.markdown(f"{size:.1f} KB")
        if c3.button("🗑️ Delete", key=f"del_{f}"):
            os.remove(os.path.join("data", f))
            st.success(f"Deleted {f}")
            st.rerun()

st.divider()
st.subheader("🧠 Vector Index")

vs = load_vectorstore()
if vs is None:
    st.warning("No FAISS index found.")
else:
    st.success("FAISS index loaded.")

c1, c2 = st.columns(2)
if c1.button("🔁 Rebuild Index from data/", use_container_width=True):
    with st.spinner("Rebuilding..."):
        docs = load_documents_from_dir("data")
        if not docs:
            st.error("No documents to index.")
        else:
            chunks = split_documents(docs)
            new_vs = create_vectorstore(chunks)
            save_vectorstore(new_vs)
            st.success(f"Indexed {len(chunks)} chunks from {len(files)} files.")

if c2.button("⚠️ Delete Index", use_container_width=True):
    import shutil
    if os.path.exists("db"):
        shutil.rmtree("db")
        os.makedirs("db", exist_ok=True)
        st.success("Index deleted.")
        st.rerun()
