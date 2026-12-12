# AI Knowledge Assistant

An AI-powered document assistant that allows users to upload PDFs, ask questions, and receive context-aware answers using Retrieval-Augmented Generation (RAG).

## System Architecture

```mermaid
flowchart LR
    U["User / Browser"]

    subgraph GCP["GCP Compute Engine VM - Docker Compose"]
        N["Nginx Reverse Proxy"]
        R["React Frontend"]
        F["FastAPI Backend"]
        DB[("PostgreSQL + pgvector")]
    end

    GEM["Google Gemini API"]

    U -->|"HTTP"| N
    N -->|"Serves UI"| R
    R -->|"API Calls"| N
    N -->|"API Requests"| F
    F <-->|"SQL / Vector Search"| DB
    F <-->|"Embeddings / LLM"| GEM
```
