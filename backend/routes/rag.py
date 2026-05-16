from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from rag.retriever import rag_query, update_embeddings

router = APIRouter(prefix="/rag")

class SearchRequest(BaseModel):
    query: str

@router.post("/search")
def rag_search(request: SearchRequest):
    if not request.query:
        raise HTTPException(status_code=400, detail="query is required")

    result = rag_query(request.query)
    return result

@router.post("/update-embeddings")
def update_emb():
    update_embeddings()
    return {"message": "Embeddings updated"}
