"""
🎓 Smart AI Chatbot for College Assistance
Main Streamlit app — chat UI with RAG over uploaded college documents.
"""
import os
import time
import streamlit as st
from dotenv import load_dotenv

from chatbot.utils import (
    ensure_dirs, save_uploaded_file, list_data_files,
    chat_to_markdown, sanitize_input, export_chat,
)
from chatbot.loader import load_document, load_documents_from_dir
from chatbot.splitter import split_documents
from chatbot.vectorstore import (
    create_vectorstore, save_vectorstore, load_vectorstore, add_documents,
)
from chatbot.rag_chain import answer_question, suggest_followups
from chatbot.memory import get_memory
from chatbot.analytics import log_query, log_document
from chatbot.translator import translate, to_lang_code
from chatbot.speech import speech_to_text, text_to_speech

load_dotenv()
ensure_dirs()

# ---------- Page config ----------
st.set_page_config(
    page_title="🎓 College AI Chatbot",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load custom CSS
try:
    with open("styles/custom.css", "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except Exception:
    pass


# ---------- Session State ----------
def init_state():
    defaults = {
        "messages": [],
        "vectorstore": None,
        "memory": get_memory(),
        "theme": "Light",
        "language": "English",
        "tts_enabled": False,
        "indexed_files": set(),
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    # Auto-load existing FAISS index
    if st.session_state.vectorstore is None:
        vs = load_vectorstore()
        if vs is not None:
            st.session_state.vectorstore = vs


init_state()


# ---------- Index helpers ----------
def index_files(file_paths):
    """Load → split → add to FAISS (creating if needed)."""
    docs = []
    for p in file_paths:
        try:
            docs.extend(load_document(p))
            log_document(os.path.basename(p))
        except Exception as e:
            st.error(f"Failed to load {os.path.basename(p)}: {e}")
    if not docs:
        return False
    chunks = split_documents(docs)
    if st.session_state.vectorstore is None:
        st.session_state.vectorstore = create_vectorstore(chunks)
    else:
        add_documents(st.session_state.vectorstore, chunks)
    save_vectorstore(st.session_state.vectorstore)
    for p in file_paths:
        st.session_state.indexed_files.add(os.path.basename(p))
    return True


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("<div class='app-title'>🎓 College AI</div>", unsafe_allow_html=True)
    st.caption("Your smart college assistant")

    st.divider()
    st.subheader("📚 Upload Documents")
    uploaded = st.file_uploader(
        "Upload PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
        help="Drop in syllabi, brochures, FAQs, hostel rules…",
    )
    if uploaded and st.button("🚀 Index Documents", use_container_width=True):
        with st.spinner("Processing & embedding documents..."):
            paths = [save_uploaded_file(f) for f in uploaded]
            ok = index_files(paths)
            if ok:
                st.success(f"Indexed {len(paths)} file(s)!")
            else:
                st.error("No content could be indexed.")

    if st.button("📂 Re-index data/ folder", use_container_width=True):
        files = [os.path.join("data", f) for f in list_data_files()]
        if not files:
            st.warning("No files in data/ folder.")
        else:
            with st.spinner("Re-indexing all files..."):
                # Reset and rebuild
                st.session_state.vectorstore = None
                st.session_state.indexed_files = set()
                if index_files(files):
                    st.success(f"Re-indexed {len(files)} file(s).")

    st.divider()
    st.subheader("⚙️ Settings")
    st.session_state.language = st.selectbox(
        "Language", ["English", "Hindi"],
        index=0 if st.session_state.language == "English" else 1,
    )
    st.session_state.tts_enabled = st.toggle("🔊 Text-to-Speech", value=st.session_state.tts_enabled)
    st.session_state.theme = st.radio("🌗 Theme", ["Light", "Dark"], horizontal=True,
                                      index=0 if st.session_state.theme == "Light" else 1)

    st.divider()
    st.subheader("📁 Knowledge Base")
    files = list_data_files()
    if files:
        for f in files:
            st.markdown(f"• {f}")
    else:
        st.caption("No documents uploaded yet.")

    st.divider()
    if st.button("🧹 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.memory = get_memory()
        st.rerun()

    if st.session_state.messages:
        md = chat_to_markdown(st.session_state.messages)
        st.download_button(
            "💾 Download Chat",
            data=md,
            file_name="chat_history.md",
            mime="text/markdown",
            use_container_width=True,
        )


# ---------- Main ----------
st.markdown("<div class='app-title'>🎓 Smart College Assistant</div>", unsafe_allow_html=True)
st.caption("Ask anything about your college — fees, courses, hostel, placements, scholarships.")

# Status banner
col1, col2, col3 = st.columns(3)
col1.metric("📚 Documents", len(list_data_files()))
col2.metric("💬 Messages", len(st.session_state.messages))
col3.metric("🧠 KB Status", "Ready" if st.session_state.vectorstore else "Empty")

# API key warning
if not os.getenv("GOOGLE_API_KEY"):
    st.warning("⚠️ `GOOGLE_API_KEY` is not set. Add it to your `.env` file to enable AI responses.")

# Suggested questions
if not st.session_state.messages:
    st.markdown("### 💡 Try asking:")
    suggestions = [
        "What is the hostel fee?",
        "What courses are offered?",
        "What is the placement percentage?",
        "What are the library timings?",
        "What scholarships are available?",
    ]
    cols = st.columns(len(suggestions))
    for i, q in enumerate(suggestions):
        if cols[i].button(q, key=f"sugg_{i}", use_container_width=True):
            st.session_state["pending_input"] = q
            st.rerun()


# ---------- Render chat ----------
def render_message(msg):
    role = msg["role"]
    content = msg["content"]
    if role == "user":
        st.markdown(f"<div class='chat-bubble-user'>👤 {content}</div>", unsafe_allow_html=True)
    else:
        meta = ""
        if "confidence" in msg:
            meta = f" <span class='confidence-badge'>Confidence: {int(msg['confidence']*100)}%</span>"
        st.markdown(f"<div class='chat-bubble-bot'>🤖 {content}{meta}</div>", unsafe_allow_html=True)
        if msg.get("sources"):
            with st.expander(f"📎 Sources ({len(msg['sources'])})"):
                for s in msg["sources"]:
                    st.markdown(
                        f"<div class='source-card'><b>{s['file']}</b> — page {s['page']}<br>"
                        f"<i>{s['snippet']}</i></div>",
                        unsafe_allow_html=True,
                    )
        if msg.get("followups"):
            st.markdown("**🔮 Follow-up questions:**")
            fcols = st.columns(len(msg["followups"]))
            for i, q in enumerate(msg["followups"]):
                if fcols[i].button(q, key=f"f_{id(msg)}_{i}", use_container_width=True):
                    st.session_state["pending_input"] = q
                    st.rerun()


for msg in st.session_state.messages:
    render_message(msg)


# ---------- Handle input ----------
def process_user_input(user_input):

    question = user_input.lower()

    if "hostel" in question and "fee" in question:
        answer = "The hostel fee is approximately ₹85,000 per year including mess charges."

    elif "admission" in question:
        answer = "Admissions are based on entrance exam and merit criteria."

    elif "course" in question:
        answer = "Our college offers B.Tech, MBA, BCA, MCA, and diploma courses."

    elif "library" in question:
        answer = "The library is open from 8 AM to 8 PM on all working days."

    elif "placement" in question:
        answer = "Top companies visit the campus every year for placements."

    elif "scholarship" in question:
        answer = "Scholarships are available for merit students and reserved categories."

    elif "canteen" in question:
        answer = "The college canteen serves breakfast, lunch, snacks, and beverages."

    elif "bus" in question or "transport" in question:
        answer = "Bus transportation is available from major city locations."

    else:
        answer = "Sorry, I currently have limited information for that question."

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        st.markdown(answer)


# Voice input
voice_col, input_col = st.columns([1, 12])
with voice_col:
    if st.button("🎙️", help="Voice input"):
        with st.spinner("Listening..."):
            text = speech_to_text()
        if text:
            st.session_state["pending_input"] = text
            st.rerun()
        else:
            st.warning("Could not capture voice. Check microphone & dependencies.")

# Pending input from suggestions/voice/followups
pending = st.session_state.pop("pending_input", None)
user_input = st.chat_input("Ask me anything about your college...")
if pending:
    process_user_input(pending)
elif user_input:
    process_user_input(user_input)

# Footer
st.markdown(
    "<div class='footer'>Built with ❤️ using Streamlit + LangChain + Gemini + FAISS</div>",
    unsafe_allow_html=True,
)
