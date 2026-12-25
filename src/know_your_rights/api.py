from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Query(BaseModel):
    question: str
    language: str = "en"


@app.post("/ask")
def ask(query: Query):
    return {"answer": f"Test reply to: {query.question}", "citations": []}
#D:\Know your rights\Know-your-rights\.venv\Scripts\python.exe