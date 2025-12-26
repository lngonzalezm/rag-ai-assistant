from fastapi import APIRouter
from pydantic import BaseModel
from app.services.embeddings import embed_text
from app.services.vector_store import search_similar
from app.services.llm import generate_response

router = APIRouter()


class QueryRequest(BaseModel):
    question: str
    top_k: int = 5  # opcional, por defecto 5


class RetrievedChunk(BaseModel):
    source: str
    chunk_index: int
    distance: float
    text: str


class QueryResponse(BaseModel):
    answer: str
    context_used: int
    retrieved_chunks: list[RetrievedChunk]


@router.post("/", response_model=QueryResponse)
def query_rag(payload: QueryRequest):
    question = payload.question
    top_k = payload.top_k

    q_emb = embed_text([question])[0]
    results = search_similar(q_emb, k=top_k)

    docs = results["documents"][0]
    metas = results["metadatas"][0]
    dists = results["distances"][0]

    # Concatenamos todo el contexto para el LLM/mock
    context = "\n".join(docs)

    answer = generate_response(context, question)

    retrieved = [
        RetrievedChunk(
            source=meta.get("source", "unknown"),
            chunk_index=meta.get("chunk_index", -1),
            distance=float(dist),
            text=doc,
        )
        for doc, meta, dist in zip(docs, metas, dists)
    ]

    return QueryResponse(
        answer=answer,
        context_used=len(docs),
        retrieved_chunks=retrieved,
    )
