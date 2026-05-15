"""Conversation memory wrapper."""
from langchain_classic.memory import ConversationBufferMemory


def get_memory() -> ConversationBufferMemory:
    """Return a fresh ConversationBufferMemory instance."""
    return ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
        output_key="answer",
    )
