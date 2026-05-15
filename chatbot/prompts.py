"""System prompts for the college chatbot."""
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

SYSTEM_PROMPT = """You are an intelligent college assistant chatbot.

Rules:
- Answer ONLY from the provided context below.
- If information is unavailable in the context, reply EXACTLY:
  "I could not find that information in the college knowledge base."
- Keep answers concise, accurate, and student-friendly.
- Use bullet points where helpful.
- Maintain a professional yet friendly tone.
- Never invent facts, dates, fees, or names.

Context:
---------
{context}
---------
"""

QA_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="chat_history", optional=True),
        ("human", "{question}"),
    ]
)

FOLLOWUP_PROMPT = """Based on the question and answer below, suggest 3 short, relevant follow-up questions a college student might ask next. Return them as a plain numbered list, no extra text.

Question: {question}
Answer: {answer}
"""
