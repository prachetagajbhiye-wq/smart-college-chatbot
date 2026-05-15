"""Document loaders for PDF and TXT files."""
import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document


def load_document(file_path: str) -> List[Document]:
    """Load a single document (PDF or TXT) into LangChain Documents."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == ".pdf":
            return PyPDFLoader(file_path).load()
        elif ext == ".txt":
            return TextLoader(file_path, encoding="utf-8").load()
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    except Exception as e:
        raise RuntimeError(f"Failed to load {file_path}: {e}")


def load_documents_from_dir(directory: str) -> List[Document]:
    """Load all PDF/TXT documents from a directory."""
    docs: List[Document] = []
    if not os.path.isdir(directory):
        return docs
    for fname in sorted(os.listdir(directory)):
        fpath = os.path.join(directory, fname)
        if not os.path.isfile(fpath):
            continue
        if fname.lower().endswith((".pdf", ".txt")):
            try:
                docs.extend(load_document(fpath))
            except Exception as e:
                print(f"[loader] Skipping {fname}: {e}")
    return docs
