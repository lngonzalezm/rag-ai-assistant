from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from typing import List

import pdfplumber

from app.utils.chunking import chunk_text
from app.services.embeddings import embed_text
from app.services.vector_store import add_documents

router = APIRouter()

# Extensiones que vamos a soportar
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}


def extract_text_from_pdf(file_obj) -> str:
    """
    Extrae texto de un PDF usando pdfplumber.
    file_obj es un file-like (UploadFile.file)
    """
    with pdfplumber.open(file_obj) as pdf:
        pages_text: List[str] = []
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            pages_text.append(page_text)
        return "\n".join(pages_text)


async def extract_text_from_upload(file: UploadFile) -> str:
    """
    Decide cómo extraer el texto según la extensión del archivo.
    Soporta: PDF, TXT, MD.
    """
    ext = Path(file.filename or "").suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de archivo no soportado: "
                   f"{ext or 'desconocido'}. Permitidos: PDF, TXT, MD.",
        )

    # PDF: pdfplumber sobre el file-like subyacente
    if ext == ".pdf":
        return extract_text_from_pdf(file.file)

    # TXT / MD: lee los bytes y decodifica
    raw_bytes = await file.read()

    # Intento principal con UTF-8
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        # Fallback simple, ignorando caracteres conflictivos
        text = raw_bytes.decode("latin-1", errors="ignore")

    return text


@router.post(
    "/",
    summary="Ingestar un documento (PDF, TXT, MD) en el vector store",
)
async def ingest_document(file: UploadFile = File(...)):
    """
    Recibe un archivo, extrae el texto y lo indexa en la base vectorial.
    Soporta: .pdf, .txt, .md
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="El archivo debe tener nombre.")

    source_name = file.filename
    ext = Path(source_name).suffix.lower()

    # 1) Extraer texto según tipo de archivo
    text = await extract_text_from_upload(file)

    if not text or not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No se pudo extraer texto del archivo (contenido vacío).",
        )

    # 2) Chunking
    chunks = chunk_text(text)

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="El texto extraído no generó chunks válidos.",
        )

    # 3) Embeddings
    embeddings = embed_text(chunks)

    # 4) Guardar en el vector store con metadatos de origen
    add_documents(chunks, embeddings, source=source_name)

    return {
        "status": "ok",
        "source": source_name,
        "extension": ext,
        "chunks": len(chunks),
    }
