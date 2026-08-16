from fastapi import FastAPI
from fastapi.responses import FileResponse
import uvicorn
from database import add_update_document

app = FastAPI()

@app.get("/")
def read_root():
    return FileResponse('index.html')

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)