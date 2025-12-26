import os
from typing import List, Dict, Any

import chromadb
from chromadb.config import Settings

# Carpeta persistente (se puede parametrizar por env)
CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")

# Cliente persistente con configuración explícita
client = chromadb.PersistentClient(
    path=CHROMA_PATH,
    settings=Settings(
        anonymized_telemetry=False,
    ),
)

# Colección principal
# metadata={"hnsw:space": "cosine"} indica el espacio de similitud (útil para HNSW)
collection = client.get_or_create_collection(
    name="docs",
    metadata={"hnsw:space": "cosine"},
)


def add_documents(
    chunks: List[str],
    embeddings,
    source: str,
) -> None:
    """
    Inserta chunks en la colección con metadatos básicos.

    - chunks: textos ya cortados
    - embeddings: vectores generados por Sentence-Transformers
    - source: nombre del documento original (PDF / TXT / MD)
    """
    ids: List[str] = []
    metadatas: List[Dict[str, Any]] = []

    for idx, chunk in enumerate(chunks):
        doc_id = f"{source}-{idx}"
        ids.append(doc_id)
        metadatas.append(
            {
                "source": source,
                "chunk_index": idx,
                "length": len(chunk),
            }
        )

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=list(embeddings),
        metadatas=metadatas,
    )


def search_similar(query_embedding, k: int = 5) -> Dict[str, Any]:
    """
    Búsqueda semántica básica.

    Devuelve un dict con:
    - documents: lista de listas de strings
    - metadatas: lista de listas de dicts
    - distances: lista de listas de floats
    """
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    return results
