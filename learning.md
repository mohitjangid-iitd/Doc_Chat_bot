# ChromaDB Learning Guide

## 1. Client Types: In-Memory vs. Persistent (Folder)

ChromaDB provides two main ways to run a client locally:

### A. In-Memory Client (`chromadb.Client()`)
* **How to use:**
  ```python
  import chromadb
  db_client = chromadb.Client()
  ```
* **Behavior:**
  * Stores all data in the RAM (volatile memory).
  * Data disappears completely as soon as the Python script/server stops running.
  * Very fast and useful for quick testing, prototyping, or unit tests.

### B. Persistent Client (`chromadb.PersistentClient()`)
* **How to use:**
  ```python
  import chromadb
  db_client = chromadb.PersistentClient(path="chroma_db")
  ```
* **Behavior:**
  * Stores data on the disk in the specified folder (e.g., `chroma_db`).
  * Data persists across script runs and server restarts.
  * Useful for production, development databases, and actual application usage.

---

## 2. Common ChromaDB Commands

### A. Collection Management
* **Get or Create a Collection:**
  ```python
  collection = db_client.get_or_create_collection(name="my_collection")
  ```
* **Delete a Collection:**
  ```python
  db_client.delete_collection(name="my_collection")
  ```
* **List All Collections:**
  ```python
  collections = db_client.list_collections()
  ```

### B. Adding Data
* **Add Documents, Embeddings, and Metadatas:**
  ```python
  collection.add(
      documents=["Document chunk text 1", "Document chunk text 2"],
      embeddings=[[0.1, 0.2, ...], [0.3, 0.4, ...]],
      metadatas=[{"source": "doc1.txt"}, {"source": "doc2.txt"}],
      ids=["id_1", "id_2"]
  )
  ```

### C. Retrieving Data
* **Get Everything from Collection:**
  ```python
  results = collection.get()
  ```
* **Get Specific IDs:**
  ```python
  results = collection.get(ids=["id_1"])
  ```
* **Get/Filter using Metadata (Where Clause):**
  ```python
  results = collection.get(where={"source": "doc1.txt"})
  ```

### D. Updating & Deleting Data
* **Update existing items:**
  ```python
  collection.update(
      ids=["id_1"],
      documents=["Updated text content"]
  )
  ```
* **Delete items by ID:**
  ```python
  collection.delete(ids=["id_1"])
  ```
* **Delete items by Filter:**
  ```python
  collection.delete(where={"source": "doc1.txt"})
  ```

### E. Querying / Similarity Search
* **Search for top 2 similar documents:**
  ```python
  query_results = collection.query(
      query_embeddings=[[0.1, 0.2, ...]], # Vector of the search query
      n_results=2
  )
  ```

---

## 3. Python Dataclasses (`@dataclass`)

### A. What is a Dataclass?
Introduced in Python 3.7, the `@dataclass` decorator (from the `dataclasses` module) is used to automatically generate special methods for classes, such as `__init__()`, `__repr__()`, and `__eq__()`. 

It is designed to make classes that primarily exist to **store data** cleaner and easier to write.

---

### B. Why/When to Use Dataclasses?

1. **Eliminates Boilerplate Code:** You don't need to write `def __init__(self, arg1, arg2): self.arg1 = arg1...` manually.
2. **Readable Default Representation (`__repr__`):** Printing a dataclass object shows its fields and values cleanly (e.g., `Document(id='1', content='hello')`) instead of a generic object memory address.
3. **Type Hinting:** Force-declares structure using type hints, making the code self-documenting and easier for IDEs to autocomplete.
4. **Easy Comparison (`__eq__`):** Two instances are automatically compared by their values, not by their object reference in memory.
5. **Default Values:** Setting default values is simple and clean.

---

### C. Boilerplate Comparison

#### Without Dataclass (Standard Python Class):
```python
class StandardDocument:
    def __init__(self, doc_id: str, title: str, source: str):
        self.doc_id = doc_id
        self.title = title
        self.source = source

    def __repr__(self):
        return f"StandardDocument(doc_id={self.doc_id}, title={self.title}, source={self.source})"
```

#### With Dataclass:
```python
from dataclasses import dataclass

@dataclass
class DataclassDocument:
    doc_id: str
    title: str
    source: str
```
*Both classes do the exact same thing, but the Dataclass version is much shorter and cleaner!*

---

### D. How We Used It Here (In `dta_clas.py` & `database.py`)

We refactored our dataclasses into a separate file [`dta_clas.py`](file:///c:/Users/MOHIT/Desktop/Small_projects/Doc_Chat_bot/dta_clas.py) and imported them into [`database.py`](file:///c:/Users/MOHIT/Desktop/Small_projects/Doc_Chat_bot/database.py). Here is how they are structured and why:

#### 1. `Metadata` Dataclass (in [`dta_clas.py`](file:///c:/Users/MOHIT/Desktop/Small_projects/Doc_Chat_bot/dta_clas.py))
Stores structured metadata information for every document upload, with default values for optional fields:
```python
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
```
* **Why:** Unstructured dicts are error-prone. A dataclass guarantees that mandatory fields (`doc_id`, `title`) are provided, while optional fields (`source`, `category`, etc.) fall back to clean default values.

#### 2. `Document` Dataclass (in [`dta_clas.py`](file:///c:/Users/MOHIT/Desktop/Small_projects/Doc_Chat_bot/dta_clas.py))
Represents the actual document payload containing its unique ID, content, and the structured `Metadata` object.
```python
@dataclass
class Document:
    id: str
    content: str
    metadata: Metadata
```
* **Why:** It bundles the text content and its metadata together. In `add_update_document()`, we can just pass one `doc: Document` object instead of multiple variables.

#### 3. `RAGConfig` Dataclass (in [`dta_clas.py`](file:///c:/Users/MOHIT/Desktop/Small_projects/Doc_Chat_bot/dta_clas.py))
Stores the entire configuration settings for our Retrieval-Augmented Generation (RAG) pipeline.
```python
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
```
* **Why:** 
  * **Default Values:** It provides standard configuration values so you don't have to define them every time.
  * **Single Source of Truth:** Allows us to easily pass configs to the database client class `DocumentDatabase(config=...)`.

---

## 4. Gemini Embedding Task Types (`task_type`)

When generating vector embeddings using Gemini (`gemini-embedding-001`), we pass a `task_type` in the config dictionary. This tells the embedding model the **intended use case** of the vector, allowing the model to optimize the mathematical weights for that specific task.

Here are the 3 main `task_type` options we use, and what they do:

### A. `SEMANTIC_SIMILARITY`
* **Purpose:** Comparing 2 sentences or texts.
* **How it works:** It maps sentences of similar lengths to a vector space where similar meanings are close together.
* **Use Case:** Clustering, finding duplicate questions (e.g., matching "How to install python" with "What is the installation process of python").

### B. `RETRIEVAL_DOCUMENT`
* **Purpose:** Generating embeddings for source documents/chunks to store in a database (like ChromaDB).
* **How it works:** It prepares the vector representation of a comprehensive block of text, optimizing it to be *searchable*. The model understands that this text contains the answers/context.
* **Use Case:** Used when adding documents to the database.
  ```python
  # database.py - add_update_document
  embed = self.ai_client.models.embed_content(
      model=self.config.embedding_model,
      contents=chunk,
      config={"task_type": "RETRIEVAL_DOCUMENT"}
  )
  ```

### C. `RETRIEVAL_QUERY`
* **Purpose:** Generating embedding for a user's search query (question/command).
* **How it works:** Search queries are usually short questions (e.g., "how do I configure api key?"), whereas documents are long statements. `RETRIEVAL_QUERY` is fine-tuned to connect short questions to their corresponding long-form answers in the database.
* **Use Case:** Used when a user asks a question to search the vector database.
  ```python
  # database.py - query_documents
  query_embedding = self.ai_client.models.embed_content(
      model=self.config.embedding_model,
      contents=user_query,
      config={"task_type": "RETRIEVAL_QUERY"}
  )
  ```


