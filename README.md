# RAG Dev Assistant

Aplicación full-stack que implementa un asistente RAG (Retrieval-Augmented Generation) para responder preguntas técnicas a partir de documentos PDF.  
El sistema incluye:

- Backend en **FastAPI + Python**
- Vector store con **FAISS + embeddings OpenAI**
- Frontend en **React + Vite**
- Orquestación con **Docker Compose**

---

## Arquitectura

frontend (React / Vite)  →  backend (FastAPI)
                               │
                               ├─ embeddings.py
                               ├─ vector_store.py (FAISS)
                               ├─ llm.py (OpenAI )
                               └─ chunking.py

---

## Funcionalidades

- Ingesta de PDFs y generación de embeddings
- Búsqueda semántica por similitud
- Construcción del contexto para el LLM
- Modo OpenAI con consumo de API
- UI interactiva tipo chat
- Compatible con Docker

---

## Requisitos

- Docker y Docker Compose instalados  
- Clave de API de OpenAI 

> Si no tienes clave, el sistema responde en **modo simulado** usando únicamente el contexto recuperado.

---

## Variables de entorno

Crear archivo `.env` dentro de `backend/`

OPENAI_API_KEY=tu_api_key_aqui
MODEL_NAME=gpt-4o-mini
USE_MOCK_LLM=false   # cambiar a true para modo offline

---

## Ejecución con Docker

Desde la raíz del proyecto:

docker compose build
docker compose up

Accesos:

- Frontend → http://localhost:5173
- Backend API → http://localhost:8000/docs

Detener servicios:

docker compose down

---

## Ingesta de documentos

Subir PDF, txt o MD al vector store:

POST http://localhost:8000/ingest/
form-data:
    file = <archivo.pdf>

---

## Consulta RAG

POST http://localhost:8000/query/?question=¿Cómo crear un modelo en R?

Ejemplo de respuesta:

{
  "answer": "...respuesta generada...",
  "context_used": 4
}

---


## Estructura del proyecto

backend/app/
 ├─ api/
 │   ├─ ingest.py
 │   └─ query.py
 ├─ services/
 │   ├─ embeddings.py
 │   ├─ llm.py
 │   ├─ vector_store.py
 │   └─ chunking.py
 └─ main.py

frontend/src/
 ├─ App.tsx
 ├─ components/
 └─ services/api.ts

---

## Desarrollo manual (sin Docker)

### Backend

cd backend
python -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

### Frontend

cd frontend
npm install
npm run dev

---

## Mejoras futuras

- Reranking semántico
- Persistencia FAISS en disco
- Soporte para múltiples colecciones
- Streaming de respuestas
- Tests automáticos

---

## Licencia

Proyecto académico / técnico para evaluación y pruebas.

---

## Autora

**Laura González**  
Consultora en inteligencia artificial y ciencia de datos
