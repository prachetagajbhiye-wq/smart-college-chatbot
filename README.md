# 🎓 Smart AI Chatbot for College Assistance

A modern AI-powered college assistant chatbot built with **Streamlit**, **LangChain**, **Google Gemini**, **FAISS**, and **HuggingFace embeddings**. It answers student queries by retrieving information from uploaded college PDFs/TXT documents using **Retrieval Augmented Generation (RAG)**.

## ✨ Features

### Core
- 💬 Conversational chatbot with multi-turn memory
- 📚 RAG over uploaded college documents (PDF/TXT)
- 🔎 Semantic search via FAISS + sentence-transformers
- 🧠 Prompt engineering with guardrails (no hallucinations)
- 📎 Source citations
- 📱 Responsive, modern UI

### Advanced
- ⚡ Suggested questions / FAQ quick buttons
- ⌨️ Typing animation
- 💾 Download chat history
- 🌗 Dark/light themes
- 🎙️ Voice input (Speech-to-Text)
- 🔊 Text-to-Speech responses
- 🌐 Multi-language support (English / Hindi)
- 📊 Analytics dashboard
- 🎯 Confidence scores and follow-ups

## 🏗️ Architecture

```
User → Streamlit UI
       │
       ▼
   Upload PDFs ──► PyPDFLoader ──► Text Splitter ──► HF Embeddings ──► FAISS DB
                                                                         │
   User Question ─────────────────────────► Retriever (top-k) ◄──────────┘
                                                  │
                                                  ▼
                              Prompt + Context ──► Gemini LLM
                                                  │
                                                  ▼
                                Answer + Sources + Memory
```

## 📂 Structure

```
college-chatbot/
├── app.py                  # Main Streamlit app (chat UI)
├── requirements.txt
├── README.md
├── .env.example
├── data/                   # Uploaded documents
├── db/                     # FAISS vector store
├── exports/                # Downloaded chats
├── assets/
├── chatbot/
│   ├── __init__.py
│   ├── loader.py           # PDF/TXT loading
│   ├── splitter.py         # Text chunking
│   ├── embeddings.py       # HF embeddings
│   ├── vectorstore.py      # FAISS create/save/load
│   ├── prompts.py          # System prompt
│   ├── rag_chain.py        # RAG chain w/ Gemini
│   ├── memory.py           # Conversation memory
│   ├── analytics.py        # Usage stats
│   ├── speech.py           # STT + TTS
│   ├── translator.py       # EN/HI translation
│   └── utils.py
├── pages/
│   ├── admin.py            # Document management
│   ├── analytics_dashboard.py
│   └── settings.py
└── styles/
    └── custom.css
```

## 🚀 Installation

```bash
git clone <your-repo>
cd college-chatbot
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then edit .env and add your GOOGLE_API_KEY
streamlit run app.py
```

Get a free Gemini key at https://aistudio.google.com/apikey

## ☁️ Deployment

- **Streamlit Cloud**: push to GitHub → New app → select `app.py` → add `GOOGLE_API_KEY` in Secrets.
- **HuggingFace Spaces**: SDK = Streamlit, add secret `GOOGLE_API_KEY`.
- **Render / Railway**: build `pip install -r requirements.txt`, run `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.

## 🧪 Example Test Questions

- What is the hostel fee?
- What courses are offered?
- What is the placement percentage?
- What are the library timings?
- What scholarships are available?

## 🔐 Security

- API keys via `.env` (never commit)
- Inputs sanitized
- Local FAISS storage

## 🛣️ Future Improvements

- Multi-user auth
- Persistent chat history (DB)
- Hybrid search (BM25 + dense)
- Streaming responses
- More languages
