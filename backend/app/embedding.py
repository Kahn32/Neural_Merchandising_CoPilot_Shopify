from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
import numpy as np

router = APIRouter()

# Load model at import time (could be optimized for production)
model = SentenceTransformer('all-MiniLM-L6-v2')

class EmbedRequest(BaseModel):
    query: str

class EmbedResponse(BaseModel):
    vector: list[float]

@router.post("/embed", response_model=EmbedResponse)
async def embed_query(request: EmbedRequest):
    if not request.query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    embedding: np.ndarray = model.encode(request.query)
    return EmbedResponse(vector=embedding.tolist())
