from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel

from dta_clas import RAGConfig
from database import DocumentDatabase


# ---- App state ----
# lifespan ke andar ek hi DocumentDatabase instance banega (app startup pe),
# aur poori app ki life mein reuse hoga — har request pe naya nahi banega.
app_state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = RAGConfig()
    db = DocumentDatabase(config)
    db.sync_documents("docs")
    app_state["db"] = db
    yield
    app_state.clear()


app = FastAPI(title="RAG Document Chat Bot", lifespan=lifespan)


def get_db() -> DocumentDatabase:
    return app_state["db"]


# ---- Request/response schemas ----
class QueryIn(BaseModel):
    query: str


class QueryOut(BaseModel):
    answer: str


# ---- Routes ----
@app.post("/query", response_model=QueryOut)
def query_documents(payload: QueryIn, db: DocumentDatabase = Depends(get_db)):
    answer = db.query_documents(payload.query)
    return QueryOut(answer=answer)
