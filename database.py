import os
from dotenv import load_dotenv
from google import genai
import chromadb
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,
    MarkdownTextSplitter,
)
from dta_clas import RAGConfig, Document, Metadata
from dataclasses import asdict

# API Key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

class DocumentDatabase:
    def __init__(self, config: RAGConfig):
        self.config = config
        self.ai_client = genai.Client(api_key=api_key)

        self.db_client = chromadb.PersistentClient(path=self.config.db_path)
        self.collection = self.db_client.get_or_create_collection(name=self.config.collection_name)

    def _split_doc(self, doc: Document) -> list[str]:
        technique = self.config.chunking_technique

        if technique == "recursive":
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.config.chunk_size,
                chunk_overlap=self.config.chunk_overlap,
                separators=["\n\n", "\n", " ", ""]
            )
        elif technique == "fixed":
            splitter = CharacterTextSplitter(
                chunk_size=self.config.chunk_size,
                chunk_overlap=self.config.chunk_overlap,
                separator="\n"
            )
        elif technique == "markdown":
            splitter = MarkdownTextSplitter(
                chunk_size=self.config.chunk_size,
                chunk_overlap=self.config.chunk_overlap,
            )
        else:
            raise ValueError(f"Unknown chunking_technique: {technique}")

        return splitter.split_text(doc.content)

    def _create_embaddings(self, chunks:list[str]) -> list[list[float]]:
        embeddings = []
        for chunk in chunks:
            embed = self.ai_client.models.embed_content(
                model=self.config.embedding_model,
                contents=chunk,
                config={"task_type": "RETRIEVAL_DOCUMENT"}
            )
            embeddings.append(embed.embeddings[0].values)
        return embeddings

    def add_update_document(self, doc: Document):
        existing = self.collection.get(where={"doc_id": doc.metadata.doc_id})
        if existing['ids']:
            self.collection.delete(ids=existing['ids'])

        chunks = self._split_doc(doc)
        embeds = self._create_embaddings(chunks)

        for i, emb in enumerate(embeds):
            self.collection.add(
                embeddings=emb,
                documents=chunks[i],
                ids=f"{doc.metadata.doc_id}_{i}",
                metadatas=asdict(doc.metadata)
            )
        return True
    
    def query_documents(self, user_query: str) -> str:
        # Step 1-2: query embed karo
        query_embedding = self.ai_client.models.embed_content(
            model=self.config.embedding_model,
            contents=user_query,
            config={"task_type": "RETRIEVAL_QUERY"}   # note: yeh task_type document add karte waqt wala se ALAG hai
        ).embeddings[0].values

        # Step 3: ChromaDB se similar chunks retrieve karo
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=self.config.top_k
        )
        retrieved_chunks = results['documents'][0]   # yeh actual TEXT hai, embeddings nahi

        # Step 4: prompt banao
        context = "\n\n".join(retrieved_chunks)
        prompt = f"{self.config.system_prompt}\n\nContext:\n{context}\n\nQuestion: {user_query}"

        # Step 5-6: LLM se answer generate karwao
        response = self.ai_client.models.generate_content(
            model=self.config.chat_model,
            contents=prompt,
            config={"temperature": self.config.temperature}
        )
        return response.text

    