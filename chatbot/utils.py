"""Misc helper utilities."""
import os
import re
import json
from datetime import datetime
from typing import List, Dict

DATA_DIR = "data"
EXPORTS_DIR = "exports"


def ensure_dirs() -> None:
    for d in (DATA_DIR, "db", EXPORTS_DIR, "assets"):
        os.makedirs(d, exist_ok=True)


def sanitize_filename(name: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return name or "file"


def save_uploaded_file(uploaded_file) -> str:
    """Persist a Streamlit UploadedFile to data/ and return path."""
    ensure_dirs()
    fname = sanitize_filename(uploaded_file.name)
    path = os.path.join(DATA_DIR, fname)
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return path


def list_data_files() -> List[str]:
    ensure_dirs()
    return sorted(
        f for f in os.listdir(DATA_DIR)
        if f.lower().endswith((".pdf", ".txt"))
    )


def export_chat(messages: List[Dict]) -> str:
    """Save chat history as a markdown file. Returns path."""
    ensure_dirs()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(EXPORTS_DIR, f"chat_{ts}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Chat Export — {ts}\n\n")
        for m in messages:
            role = m.get("role", "user").capitalize()
            f.write(f"## {role}\n\n{m.get('content','')}\n\n")
            srcs = m.get("sources") or []
            if srcs:
                f.write("**Sources:**\n")
                for s in srcs:
                    f.write(f"- {s['file']} (p.{s['page']})\n")
                f.write("\n")
    return path


def chat_to_markdown(messages: List[Dict]) -> str:
    out = ["# College Chatbot Conversation\n"]
    for m in messages:
        role = m.get("role", "user").capitalize()
        out.append(f"## {role}\n\n{m.get('content','')}\n")
    return "\n".join(out)


def sanitize_input(text: str) -> str:
    if not text:
        return ""
    return text.strip()[:2000]
