# Documentación Técnica — RAG Dev Assistant

## 1. Visión general del proyecto

**RAG Dev Assistant** es una aplicación full‑stack basada en el patrón **RAG (Retrieval Augmented Generation)**.
Permite cargar documentos técnicos (PDF, TXT, MD), indexarlos mediante embeddings y realizar preguntas que son
respondidas por un modelo LLM usando únicamente el contexto recuperado del vector store.

El objetivo del proyecto es demostrar:

- Arquitectura moderna para aplicaciones IA.
- Separación de responsabilidades Frontend / Backend.
- Procesamiento de documentos, embeddings y chunking.
- Búsqueda semántica con ranking de relevancia.
- Orquestación de contenedores con Docker Compose.
- Buenas prácticas de seguridad (variables de entorno y secrets).

---

## 2. Arquitectura de alto nivel

```mermaid
flowchart LR
    U[Usuario] --> FE[Frontend<br/>React + Vite]
    FE -->|REST JSON| BE[Backend<br/>FastAPI]
    BE -->|/ingest| VS[(Vector Store<br/>Chroma + FAISS)]
    BE -->|/query| VS
    BE --> LLM[(OpenAI<br/>gpt‑4o‑mini)]

    subgraph Storage
        VS
    end
```

**Componentes principales**

| Capa | Tecnología | Rol |
|-----|---------|----|
| Frontend | React + Vite + TypeScript | UI estilo chat |
| Backend | FastAPI + Python | API, RAG, embeddings |
| Vector Store | ChromaDB (HNSW) | Persistencia de embeddings |
| LLM | OpenAI API | Generación de respuestas |
| Infraestructura | Docker Compose | Orquestación multi‑servicio |

---

## 3. Estructura del repositorio

```
rag-ai-assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── ingest.py
│   │   │   └── query.py
│   │   ├── services/
│   │   │   ├── embeddings.py
│   │   │   ├── vector_store.py
│   │   │   └── llm.py
│   │   ├── utils/
│   │   │   └── chunking.py
│   │   └── main.py
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── services/api.ts
│   └── Dockerfile
│
├── docker-compose.yml
└── README.md
```

---

## 4. Backend — Diseño y flujo RAG

### 4.1 Endpoints expuestos

| Método | Ruta | Función |
|-------|------|--------|
| `POST` | `/ingest/` | Procesa e indexa documentos |
| `POST` | `/query/` | Ejecuta consulta RAG y genera respuesta |

---

### 4.2 Flujo de ingesta de documentos

```mermaid
sequenceDiagram
    participant U as Usuario
    participant API as FastAPI /ingest
    participant EXT as Extracción de texto
    participant CH as Chunking
    participant EMB as Embeddings
    participant DB as Vector Store

    U->>API: Subir archivo
    API->>EXT: Detectar tipo y extraer texto
    EXT-->>API: Texto plano
    API->>CH: Dividir en chunks
    CH-->>API: Lista de fragmentos
    API->>EMB: Generar embeddings
    EMB-->>API: Vectores
    API->>DB: Guardar embeddings + metadatos
    DB-->>API: OK
    API-->>U: {status: ok, chunks: N}
```

**Características técnicas**

- Soporta:
  - `.pdf`
  - `.txt`
  - `.md`
- Chunking configurable.
- Metadatos incluidos:
  - `source`
  - `chunk_index`
  - `char_len`
- Persistencia en colección ChromaDB.

---

### 4.3 Flujo de consulta RAG

```mermaid
sequenceDiagram
    participant U as Usuario
    participant API as /query
    participant EMB as Embedding pregunta
    participant DB as Vector Store
    participant LLM as OpenAI

    U->>API: pregunta
    API->>EMB: embed(question)
    EMB-->>API: vector q
    API->>DB: query(top_k)
    DB-->>API: chunks relevantes
    API->>LLM: prompt(contexto + pregunta)
    LLM-->>API: respuesta
    API-->>U: answer + contexto usado
```

**Implementa:**

- Búsqueda semántica
- Ranking por similitud
- Recuperación Top‑K
- Construcción de contexto dinámico
- Llamada al modelo LLM con prompt técnico controlado

---

## 5. Vector Store e índices

- Motor: **ChromaDB**
- Algoritmo: **HNSW (Hierarchical Navigable Small World)**
- Métrica: **cosine similarity**
- Persistencia local configurable
- Optimización:
  - indexación incremental
  - atributos de metadata
  - consultas en milisegundos

Esto cumple los requisitos:

- ✔ Índices eficientes para búsquedas rápidas  
- ✔ Ranking de relevancia basado en distancia  
- ✔ Persistencia entre ejecuciones

---

## 6. Servicios internos del backend

### 6.1 `chunking.py`

- Control de tamaño configurable
- Evita ruptura semántica de frases
- Balance contexto‑costo LLM

### 6.2 `embeddings.py`

- Conversión de texto → vector flotante
- Reutilizable en ingesta y consulta

### 6.3 `vector_store.py`

- Abstracción sobre Chroma:
  - `add_documents()`
  - `query_topk()`

### 6.4 `llm.py`

- Llama modelo OpenAI
- Prompt técnico guiado
- Manejo de errores y cuota
- Variables de entorno seguras

---

## 7. Frontend — React + Vite

Características UI:

- Interfaz estilo chat
- Historial de preguntas y respuestas
- Llamadas HTTP al backend
- API configurable vía:

```
VITE_API_URL=http://localhost:8000
```

Arquitectura UI simple y extensible.

---

## 8. Docker & despliegue

### 8.1 Multi‑stage builds

- `backend/Dockerfile`
  - Etapa build → dependencia mínima Python slim
- `frontend/Dockerfile`
  - Etapa build Node
  - Etapa deploy Nginx

Beneficios:

- imágenes ligeras
- menor superficie de ataque
- menor tiempo de build

### 8.2 Docker Compose

Servicios:

- `backend`
- `frontend`

Ambos corren en red interna.

---

## 9. Seguridad y configuración

Buenas prácticas aplicadas:

- No se suben `.env` al repo
- Variables controladas por entorno
- API keys fuera del código fuente
- GitHub secret scanning cumplido

Variables principales:

```
OPENAI_API_KEY=...
MODEL_NAME=gpt-4o-mini
```

---

## 10. Posibles extensiones futuras

- Streaming de respuestas
- Re‑ranking con cross‑encoder
- Manejo multi‑colección de documentos
- Panel de administración de documentos
- Autenticación de usuario
- Observabilidad y logging avanzado
- Exportación de contexto a PDF/JSON

---

## 11. Estado del entregable técnico

Este proyecto cumple:

-  Ingesta de documentos PDF/TXT/MD
-  Chunking configurable
-  Búsqueda semántica
-  Ranking de relevancia
-  Persistencia con índices eficientes
-  Integración LLM vía API
-  Frontend funcional
-  Backend estructurado
-  Docker multi‑stage
-  Buenas prácticas de seguridad

---

##  12. Conclusión

El sistema implementa una arquitectura **RAG real, modular y escalable**, demostrando dominio en:

- Ingeniería backend en Python
- Integración LLM + embeddings
- Frontend moderno en React
- Diseño arquitectónico limpio
- Seguridad y despliegue profesional

