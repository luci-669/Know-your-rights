from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from know_your_rights.llm.gemma_client import GemmaBusy
from know_your_rights.services.rag_service import answer

app = FastAPI()


class Query(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=2, max_length=1000)
    language: Literal["auto", "English", "Hindi", "Gujarati"] = "auto"


@app.post("/ask")
def ask(query: Query):
    try:
        return answer(query.question, query.language)
    except GemmaBusy:
        raise HTTPException(503, "The service is busy. Please try again in a minute.")