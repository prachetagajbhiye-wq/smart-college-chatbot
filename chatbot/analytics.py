"""Lightweight analytics tracker (JSON-based)."""
import json
import os
from datetime import datetime
from typing import Dict, Any, List

ANALYTICS_FILE = "exports/analytics.json"


def _load() -> Dict[str, Any]:
    if not os.path.exists(ANALYTICS_FILE):
        return {"queries": [], "documents": []}
    try:
        with open(ANALYTICS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"queries": [], "documents": []}


def _save(data: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(ANALYTICS_FILE), exist_ok=True)
    with open(ANALYTICS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def log_query(question: str, elapsed: float, confidence: float) -> None:
    data = _load()
    data["queries"].append(
        {
            "question": question,
            "elapsed": elapsed,
            "confidence": confidence,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )
    _save(data)


def log_document(filename: str) -> None:
    data = _load()
    data["documents"].append(
        {"filename": filename, "timestamp": datetime.utcnow().isoformat()}
    )
    _save(data)


def get_stats() -> Dict[str, Any]:
    data = _load()
    queries: List[Dict[str, Any]] = data.get("queries", [])
    docs: List[Dict[str, Any]] = data.get("documents", [])
    avg = round(sum(q["elapsed"] for q in queries) / len(queries), 2) if queries else 0.0
    # Most asked
    counts: Dict[str, int] = {}
    for q in queries:
        key = q["question"].strip().lower()
        counts[key] = counts.get(key, 0) + 1
    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]
    return {
        "total_queries": len(queries),
        "total_documents": len(docs),
        "avg_response_time": avg,
        "top_questions": top,
        "queries": queries,
        "documents": docs,
    }


def reset() -> None:
    _save({"queries": [], "documents": []})
