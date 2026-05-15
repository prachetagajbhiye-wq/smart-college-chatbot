import os
import time
from typing import Dict, Any, List, Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser

from .prompts import QA_PROMPT, FOLLOWUP_PROMPT
from .vectorstore import similarity_search_with_score


def get_llm(temperature: float = 0.2):
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY missing in .env file")

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=api_key,
        temperature=temperature,
    )


def _format_context(docs: List[Document]) -> str:
    if not docs:
        return "No context available."

    return "\n\n".join([doc.page_content for doc in docs])


def answer_question(
    vectorstore,
    question: str,
    chat_history: Optional[list] = None,
    k: int = 4,
) -> Dict[str, Any]:

    start = time.time()

    try:
        results = similarity_search_with_score(vectorstore, question, k=k)

        docs = [d for d, _ in results]

        context = _format_context(docs)

        llm = get_llm()

        chain = QA_PROMPT | llm | StrOutputParser()

        answer = chain.invoke(
            {
                "context": context,
                "question": question,
                "chat_history": chat_history or [],
            }
        )

        return {
            "answer": answer,
            "sources": [],
            "confidence": 1.0,
            "elapsed": round(time.time() - start, 2),
        }

    except Exception as e:
        return {
            "answer": f"Error: {str(e)}",
            "sources": [],
            "confidence": 0.0,
            "elapsed": round(time.time() - start, 2),
        }


def suggest_followups(question: str, answer: str):

    try:
        llm = get_llm(temperature=0.5)

        response = llm.invoke(
            FOLLOWUP_PROMPT.format(
                question=question,
                answer=answer,
            )
        )

        text = response.content

        lines = [
            line.strip("- ")
            for line in text.split("\n")
            if line.strip()
        ]

        return lines[:3]

    except:
        return []