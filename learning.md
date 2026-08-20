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

---

## 5. Content-Hash Based Incremental Indexing

### Problem
Re-embedding every document on every run is wasteful — each embedding call is a real API request (cost + time). If a document's content hasn't changed since the last run, there's no reason to re-embed it.

### Solution: Hash the content, compare before re-embedding
```python
def _hash_content(self, content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def add_update_document(self, doc: Document) -> bool:
    new_hash = self._hash_content(doc.content)
    existing = self.collection.get(where={"doc_id": doc.metadata.doc_id})

    if existing['ids']:
        old_hash = existing['metadatas'][0].get('content_hash', '')
        if old_hash == new_hash:
            return False   # unchanged — skip re-embedding entirely
        self.collection.delete(ids=existing['ids'])

    doc.metadata.content_hash = new_hash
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
```

### Key points
* `content_hash` is stored as a field in `Metadata`, so it persists on disk (ChromaDB `PersistentClient` writes it automatically) — no separate save/load logic needed. First run: no existing hash found → embed + store hash. Later runs: hash compared → same content is skipped, changed content is deleted + re-embedded.
* **Where clause vs guessing chunk ids:** Original id scheme was `f"{doc_id}_{i}"` per chunk (e.g. `"uuid1_0"`, `"uuid1_1"`). You can't look up a document by `doc_id` directly using `collection.get(ids=[doc_id])` because that exact string was never stored as an id — only the chunk-suffixed versions were. Fix: query by **metadata filter** instead — `collection.get(where={"doc_id": doc_id})` — which finds all chunks belonging to that document regardless of how many chunks exist, so nothing is orphaned if chunk count changes between versions.
* Return value (`True`/`False`) tells the caller whether anything was actually indexed vs skipped — used by `sync_documents` for logging.

---

## 6. Syncing an Entire Folder — `sync_documents`

### Why a separate method from `add_update_document`
`add_update_document` operates on **one** `Document` at a time — that's its job (split → embed → store). Looping over a folder of files, reading them, and building `Document` objects is a **different concern** (orchestration), so it lives in its own method: `sync_documents`.

```python
def sync_documents(self, docs_dir: str = "docs"):
    disk_doc_ids = set()

    for filename in os.listdir(docs_dir):
        filepath = os.path.join(docs_dir, filename)
        if not os.path.isfile(filepath):
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        doc_id = filename
        disk_doc_ids.add(doc_id)

        doc = Document(
            id=doc_id,
            content=content,
            metadata=Metadata(doc_id=doc_id, title=filename, source=filepath)
        )
        changed = self.add_update_document(doc)
        print(f"Indexed: {filename}" if changed else f"Unchanged, skipped: {filename}")

    # Cleanup: remove chunks for files that were deleted from disk
    all_in_db = self.collection.get()
    db_doc_ids = set(m['doc_id'] for m in all_in_db['metadatas'])
    removed = db_doc_ids - disk_doc_ids
    for doc_id in removed:
        stale = self.collection.get(where={"doc_id": doc_id})
        self.collection.delete(ids=stale['ids'])
        print(f"Removed (deleted from disk): {doc_id}")
```

### What this handles per run
* **New file on disk** → not in collection yet → added.
* **Changed file** → hash mismatch inside `add_update_document` → old chunks deleted, new ones added.
* **Unchanged file** → hash matches → skipped, no API cost.
* **File deleted from disk** → its `doc_id` no longer appears in `disk_doc_ids`, so its chunks get cleaned up from the collection too.

### Cost note
Scanning is cheap every run (file reads, hash compares, local ChromaDB `get()` calls — all local, no network). The **expensive** part — Gemini embedding API calls — only happens for files that actually changed. So calling `sync_documents()` on every app startup is safe and fast when nothing changed.

---

## 7. Class Design: One Collection, Not One Document

Initially confusing point: `DocumentDatabase(config)` is instantiated **once**, representing an entire collection/knowledge-base (one `db_path` + `collection_name`) — not "one instance per document."

* **The class itself** = wrapper around a collection (folder-level scope).
* **Its methods** (`add_update_document`, `_split_doc`, `_create_embaddings`) = operate at single-document granularity, because add/update/delete are naturally per-document operations.
* **`query_documents`** = operates across the *whole* collection (`self.collection.query(...)` searches everything indexed).
* **`sync_documents`** = the folder-level loop, living inside the same class, calling `self.add_update_document(doc)` once per file.

No need for a separate "loader" or "sync manager" class — it would just need the same `self.collection`/`self.config`/`self.ai_client` passed in anyway, adding indirection with no real benefit.

### How to actually use it
```python
config = RAGConfig()                  # 1. build config (defaults or overrides)
db = DocumentDatabase(config)         # 2. one instance = one collection/knowledge-base
db.sync_documents("docs")             # 3. syncs entire folder, incremental
db.query_documents("some question")   # 4. queries across everything indexed
```

---

## 8. Configurable Chunking — Dispatch Pattern

To support comparing chunking techniques later (experiment phase), `_split_doc` picks a splitter based on `config.chunking_technique` instead of hardcoding one:

```python
from typing import Literal

# in RAGConfig:
chunking_technique: Literal["recursive", "fixed", "markdown"] = "recursive"
```

```python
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
```

* `RecursiveCharacterTextSplitter` — general purpose, tries `\n\n` → `\n` → space → char as fallback separators.
* `CharacterTextSplitter` — naive, splits on one fixed separator only.
* `MarkdownTextSplitter` — MD-aware, respects header structure so content under a heading tends to stay together.
* **`Literal[...]` type hint** — restricts allowed values for IDE/type-checker autocomplete and warnings, but is **not enforced at runtime**. The `else: raise ValueError(...)` branch is the actual runtime safety net — the two work together (one is dev-time hinting, the other is a real guard).
* To add a new technique later (e.g. `"semantic"`, which needs an embedding model to decide split points via `SemanticChunker`), two places must be updated together: the `Literal[...]` list and the `elif` branch — otherwise they go out of sync silently.

To compare techniques in the experiment phase: just build multiple `RAGConfig` instances with different `chunking_technique` values and run the same pipeline — no code changes needed.

---

## 9. Query Flow — Why Text, Not Embeddings, Goes to the LLM

Common confusion: after retrieving similar chunks via embeddings, what gets sent to the LLM — the embeddings or the actual text?

**Answer: the actual text (language chunks), never embeddings.**

Embeddings only exist to do **similarity search** — finding which stored chunks are semantically closest to the query vector. Once ChromaDB returns the top-k matching chunks, the embeddings' job is done. The LLM has no way to interpret a raw vector like `[0.023, -0.451, ...]` — it only understands natural language text.

```python
def query_documents(self, user_query: str) -> str:
    # 1. Embed the query (note: RETRIEVAL_QUERY task_type, not RETRIEVAL_DOCUMENT)
    query_embedding = self.ai_client.models.embed_content(
        model=self.config.embedding_model,
        contents=user_query,
        config={"task_type": "RETRIEVAL_QUERY"}
    ).embeddings[0].values

    # 2. Similarity search in ChromaDB — returns actual TEXT, not vectors
    results = self.collection.query(
        query_embeddings=[query_embedding],
        n_results=self.config.top_k
    )
    retrieved_chunks = results['documents'][0]   # plain text

    # 3. Build the prompt from text
    context = "\n\n".join(retrieved_chunks)
    prompt = f"{self.config.system_prompt}\n\nContext:\n{context}\n\nQuestion: {user_query}"

    # 4. Generate answer
    response = self.ai_client.models.generate_content(
        model=self.config.chat_model,
        contents=prompt,
        config={"temperature": self.config.temperature}
    )
    return response.text
```

Full flow: `query text → embed (RETRIEVAL_QUERY) → ChromaDB similarity search → retrieved chunk TEXT → combined into prompt with system prompt + question → LLM generates answer from text`.

---

## 10. FastAPI Layer — Dependency Injection + Lifespan

### Why not just a global variable
A plain global works, but FastAPI's `lifespan` + `Depends` pattern is the proper way to manage a shared resource (`DocumentDatabase` instance) across the app's lifetime — cleaner for testing, and it's the idiomatic FastAPI pattern.

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from pydantic import BaseModel

from dta_clas import RAGConfig
from database import DocumentDatabase

app_state: dict = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    config = RAGConfig()
    db = DocumentDatabase(config)
    db.sync_documents("docs")     # auto-sync docs on startup — see note below
    app_state["db"] = db
    yield
    app_state.clear()

app = FastAPI(title="RAG Document Chat Bot", lifespan=lifespan)

def get_db() -> DocumentDatabase:
    return app_state["db"]

class QueryIn(BaseModel):
    query: str

class QueryOut(BaseModel):
    answer: str

@app.post("/query", response_model=QueryOut)
def query_documents(payload: QueryIn, db: DocumentDatabase = Depends(get_db)):
    answer = db.query_documents(payload.query)
    return QueryOut(answer=answer)
```

* `lifespan` creates **one** `DocumentDatabase` instance when the app starts, reused for the app's entire life — not recreated per request (avoids reopening the ChromaDB connection / genai client on every call).
* `Depends(get_db)` injects that same instance into route handlers.
* **Why `sync_documents("docs")` lives inside `lifespan`:** guarantees the collection is populated before any `/query` request can hit it. Root cause of an earlier bug — querying returned "no information" because `sync_documents` had never actually been run (or was run from a different working directory, creating a mismatched `chroma_db/` folder via the relative `db_path`). Putting sync in `lifespan` makes this class of bug impossible — every app start guarantees a synced state.
* **Cost of syncing on every startup:** cheap operations (file reads, hash checks, local ChromaDB `get()` calls) happen every time regardless of whether anything changed. The expensive part — actual Gemini embedding API calls — only fires for files that are new or changed. So repeated startups (e.g. `--reload` during dev) stay fast once everything is already synced.

### No admin endpoints, for now
Only `/query` is exposed publicly (no auth needed — it's read-only Q&A). Add/update/delete/sync are **not** exposed as API routes — they're called directly via Python (inside `lifespan`, or standalone scripts) since only the developer needs them right now. Real auth (JWT/RBAC — already covered in CS concepts) will be added when this gets integrated into ZenTable as an admin-only feature.

---

## 11. System Prompt Design — Scoping, Format, Fallback

### Problem with a weak prompt
Starting point was just:
```python
system_prompt: str = "Answer only using the provided context."
```
This only prevents the model from going outside the retrieved context — it says nothing about **how** to answer (length, tone, format). Result: Gemini defaulted to long, heavily-markdown-formatted answers (headers, bullet points, bold text) — fine for a report, bad for a chatbot widget.

### Improved prompt — combines scope, fallback, and format rules
```python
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
```

### What each part does
* **Scope lock** — restricts answers to ZenTable topics only; explicitly blocks unrelated general-knowledge questions (mentally categorized as `PLATFORM_HELP` vs `UNKNOWN` intent).
* **Fallback message** — a fixed, specific response when the context doesn't contain the answer, instead of a vague "I don't know."
* **Anti-hallucination rule** — explicit instruction not to invent features/prices/steps not present in the retrieved context.
* **Format rules** — plain text, no markdown, short answers, bullets only when explicitly asked for a list.

### Important caveat — this is not a hard guarantee
LLMs follow system prompts **probabilistically**, not deterministically — especially smaller/cheaper models like `gemini-3.5-flash-lite`. An edge case (e.g. a cleverly-phrased unrelated question) could occasionally slip through. For a production-grade hard guarantee, the plan is to add an **intent classification layer** later: a separate, cheap LLM call classifies the incoming query as `PLATFORM_HELP` or `UNKNOWN` *before* the RAG pipeline runs, so out-of-scope queries never even reach retrieval/generation. Not needed for the current experiment/prototype phase — the system prompt alone is sufficient for now.


---

## HTML / CSS / JS — Frontend Basics & FastAPI Integration

---

### 1. File Serving — Types

Jab hum koi website browser mein open karte hain, browser ko 3 cheezein chahiye hoti hain:

| File | Kaam |
|------|------|
| `index.html` | Page ka structure (skeleton) |
| `style.css` | Page ki styling (colours, layout, fonts) |
| `script.js` | Page ka behaviour (buttons, API calls) |

#### A. Direct File Open (`file://` protocol)
```
User double-clicks index.html
Browser reads it from the disk directly
CSS and JS bhi disk se automatically milte hain
```
* Koi server nahi chahiye.
* Sirf local testing ke liye kaam aata hai.

#### B. Server se serve karna (`http://` protocol)
```
Browser sends  →  GET http://localhost:8000/
Server responds →  index.html ka HTML content
Browser reads HTML, finds CSS and JS links
Browser sends  →  GET http://localhost:8000/static/style.css
Browser sends  →  GET http://localhost:8000/static/script.js
```
* **Agar server ke paas in paths ke liye koi route nahi hai → 404 error aayega.**
* Isliye hume explicitly server ko batana padta hai ki yeh files kahan se do.

---

### 2. FastAPI mein Files Serve Karna

#### A. `FileResponse` — Single file ke liye explicit route
```python
from fastapi.responses import FileResponse

@app.get("/")
def read_index():
    return FileResponse("index.html")
```
* Ek hi file ke liye acha hai (jaise root page).
* Har file ke liye alag route banana padta hai (CSS, JS ke liye bhi alag alag).

#### B. `StaticFiles` mount — Poore folder ke liye (Recommended)
```python
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
```

**Teen parts:**
| Part | Matlab |
|------|--------|
| `"/static"` | URL path — browser is URL pe request karega |
| `directory="static"` | Physical folder — computer par is folder mein files dhoondhega |
| `name="static"` | Internal nickname — `url_for()` mein use hota hai |

**Kaise kaam karta hai:**
* Browser `GET /static/style.css` request bhejta hai.
* FastAPI `static/` folder mein `style.css` file dhoondhta hai.
* File mil gayi → browser ko bhej deta hai.
* Koi naya file add karo `static/` folder mein → automatically serve ho jayega, naya route nahi likhna!

**Folder structure:**
```
project/
├── main.py
├── index.html
└── static/
    ├── style.css
    └── script.js
```

---

### 3. HTML Structure (`index.html`)

```html
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doc Chat Bot</title>
    <link rel="stylesheet" href="/static/style.css">   <!-- CSS link -->
</head>

<body>
    <div id="chat">
        <div id="messages"></div>          <!-- Yahan messages append honge JS se -->

        <div id="inputArea">
            <input id="question" type="text" placeholder="Ask a question">
            <button id="askButton">Ask</button>
        </div>
    </div>

    <script src="/static/script.js" defer></script>   <!-- JS link -->
</body>

</html>
```

**Key points:**
* `<link rel="stylesheet" href="...">` → CSS ko `<head>` mein link karo.
* `<script src="..." defer>` → JS ko `<body>` ke end mein link karo. `defer` matlab: HTML parse hone ke baad JS chalega, pehle nahi.
* `id="..."` → JS mein `document.getElementById()` se pakadne ke liye unique names.
* `<div id="messages"></div>` → Shuru mein khaali hai; JS dynamically messages iske andar daalega.

---

### 4. Backend ko Frontend se Connect Karna (JS `fetch` API)

Python mein `requests` library se POST request:
```python
import requests
response = requests.post("/query", json={"query": "Hello?"})
data = response.json()
print(data["answer"])
```

JavaScript mein built-in `fetch` se POST request:
```javascript
async function askQuestion(userQuery) {
    // 1. Payload banana (Python dict ki tarah)
    const payload = {
        query: userQuery
    };

    // 2. POST request bhejna
    const response = await fetch("/query", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"  // Server ko batao ki JSON aa raha hai
        },
        body: JSON.stringify(payload)  // JS Object → JSON String (Python ka json.dumps)
    });

    // 3. Response se data nikalna
    const data = await response.json();  // Python ka response.json()

    // 4. Answer return karna
    return data.answer;  // Python ka data["answer"] ya data.answer dono chalte hain JS mein
}
```

**Python vs JS comparison:**
| Python | JavaScript |
|--------|-----------|
| `dict = {"key": "value"}` | `const obj = { key: "value" }` |
| `json.dumps(dict)` | `JSON.stringify(obj)` |
| `json.loads(string)` | `JSON.parse(string)` |
| `response.json()` | `await response.json()` |
| `data["answer"]` | `data.answer` ya `data["answer"]` |
| `async def fn():` | `async function fn()` |
| `await something` | `await something` (same!) |

---

### 5. JavaScript DOM — Page mein elements banana aur dikhana

**DOM (Document Object Model)** = Browser ka HTML ka representation jo JS se control ho sakta hai.

```javascript
// HTML se element pakadna (Python ka dictionary lookup jaisa)
const questionBox = document.getElementById("question");
const askButton   = document.getElementById("askButton");
const messages    = document.getElementById("messages");

// Naya HTML element banana
const div = document.createElement("div");   // <div></div> ban gaya memory mein

// Element ko CSS class dena (style.css mein defined)
div.classList.add("user-message");

// Element ke andar text daalna
div.textContent = "Hello!";

// Element ko page par daalana (#messages ke andar)
messages.appendChild(div);

// Auto scroll to bottom
messages.scrollTop = messages.scrollHeight;
```

---

### 6. JavaScript Event Listeners

Event listeners = "Jab yeh button click ho, yeh kaam karo" (callbacks).

```javascript
// Button click listener
askButton.addEventListener("click", async () => {
    // yeh code button click hone par chalega
});

// Keyboard listener (Enter key support)
questionBox.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        askButton.click();  // Programmatically button click karo
    }
});
```

---

### 7. UX Best Practices Implemented

| Feature | Code | Kyun zaroori hai |
|---------|------|-----------------|
| **Empty input guard** | `if (!question) return;` | Blank messages server pe nahi jaani chahiye |
| **Input clear on send** | `questionBox.value = "";` | User ko pata chale message gaya, next ke liye ready |
| **Button disable** | `askButton.disabled = true/false` | Double-click se duplicate requests rokna |
| **Loading placeholder** | `botMessage.textContent = "Thinking..."` | User ko pata chale response aa raha hai |
| **Auto-scroll** | `messages.scrollTop = messages.scrollHeight` | Naye messages hamesha visible rahein |
| **Error handling** | `try/catch/finally` | Server down ho toh app crash na ho |
| **Enter key support** | `keydown` listener | Mouse tak jaane ki zaroorat nahi |

```javascript
askButton.addEventListener("click", async () => {
    const question = questionBox.value.trim();
    if (!question) return;                      // Guard

    askButton.disabled = true;                  // Disable
    questionBox.value = "";                     // Clear input

    // User bubble
    const userMessage = document.createElement("div");
    userMessage.classList.add("user-message");
    userMessage.textContent = question;
    messages.appendChild(userMessage);
    messages.scrollTop = messages.scrollHeight; // Scroll

    // Bot bubble (loading state)
    const botMessage = document.createElement("div");
    botMessage.classList.add("bot-message");
    botMessage.textContent = "Thinking...";
    messages.appendChild(botMessage);
    messages.scrollTop = messages.scrollHeight; // Scroll

    try {
        const answer = await askQuestion(question);
        botMessage.textContent = answer;        // Replace with real answer
    } catch (error) {
        botMessage.textContent = "Sorry, something went wrong.";
        console.error(error);
    } finally {
        askButton.disabled = false;             // Always re-enable
    }
});
```

