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
    system_prompt: str = "Answer only using the provided context."
    temperature: float = 0.3