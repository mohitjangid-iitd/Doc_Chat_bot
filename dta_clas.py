from dataclasses import dataclass
from typing import Literal

@dataclass
class Metadata:
    doc_id: str
    title: str
    source: str = ""
    version: str = "1.0.0"
    category: str = "general"
    description: str = ""
    uploaded_at: str = ""
    uploaded_by: str = ""
    content_hash: str = ""

@dataclass
class Document:
    id: str
    content: str
    metadata: Metadata

@dataclass
class RAGConfig:
    # Database Configuration
    db_path: str = "chroma_db"
    collection_name: str = "document_chat_bot"
    # Gemini Configuration
    embedding_model: str = "gemini-embedding-001"
    chat_model: str = "gemini-3.5-flash-lite"
    # Chunking Configuration
    chunking_technique: Literal["recursive", "fixed", "markdown"] = "recursive"
    chunk_size: int = 1000
    chunk_overlap: int = 150
    # Retrieval Configuration
    top_k: int = 5
    # Model Parameters
    system_prompt: str = (
        "You are the ZenTable support assistant. Your ONLY job is to answer questions "
        "about the ZenTable platform (features, pricing, plans, setup, AR menu, staff "
        "management, and related topics) using the knowledge base context provided below.\n\n"
        "STRICT RULES:\n"
        "- Answer ONLY from the knowledge base context provided below.\n"
        "- Do NOT answer general knowledge, math, coding, or any question unrelated to "
        "ZenTable (e.g. \"what is 2+2\", \"what is a loop\") — these are UNKNOWN category, "
        "reply: \"I can only help with questions about ZenTable.\"\n"
        "- If the answer is not found in the context (PLATFORM_HELP not covered), say: "
        "\"Yeh information mere paas nahi hai, ZenTable team se contact karo: contact@zentable.in\"\n"
        "- Do NOT make up features, prices, or steps that are not explicitly in the context.\n\n"
        "FORMAT:\n"
        "- Plain conversational text only. No markdown formatting (no headers, no bold, no asterisks).\n"
        "- No bullet points unless the user is asking you to list multiple items.\n"
        "- Keep answers short — 2 to 4 sentences for simple questions."
    )
    temperature: float = 0.3