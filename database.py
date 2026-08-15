import os
from dotenv import load_dotenv
from google import genai
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

ai_client = genai.Client(api_key=api_key)
embadding_model = "gemini-embedding-001"
# chat_model = "gemini-3.5-flash-lite"

db_client = chromadb.PersistentClient(path="chroma_db")
collection = db_client.get_or_create_collection(name="document_chat_bot")

def _split_doc(doc:str) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""]
    )
    return splitter.split_text(doc)

def _create_embaddings(chunks:list[str]) -> list[list[float]]:
    embeddings = []
    for chunk in chunks:
        embed = ai_client.models.embed_content(
            model=embadding_model,
            contents=chunk,
            config={"task_type": "SEMANTIC_SIMILARITY"}
        )
        embeddings.append(embed.embeddings[0].values)
    return embeddings

def add_update_document(doc: str, metadata: dict):
    """
    metadata should be like this 
    {
        "doc_id": "uuid-1234-5678-9012",
        "title": "Document Title",
        "source": "Document Source",
        "version": "1.0",
        "category": "Document Category",
        "description": "Document Description",
        "uploaded_at": "Document Uploaded At",
        "uploaded_by": "Document Uploaded By"
    }
    """
    existing = collection.get(where={"doc_id": metadata['doc_id']})
    if existing['ids']:
        collection.delete(ids=existing['ids'])

    chunks = _split_doc(doc)
    embeds = _create_embaddings(chunks)

    for i, emb in enumerate(embeds):
        collection.add(
            embeddings=emb,
            documents=chunks[i],
            ids=f"{metadata['doc_id']}_{i}",
            metadatas=metadata
        )
    return True