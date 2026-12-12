# AI Knowledge Assistant

An AI-powered document assistant that allows users to upload PDFs, ask questions, and receive context-aware answers using Retrieval-Augmented Generation (RAG).

## System Architecture

```mermaid
flowchart LR
    U["User / Browser"]

    subgraph GCP["Google Cloud Platform - Compute Engine VM"]
        subgraph Docker["Docker Compose"]
            N["Nginx<br/>Reverse Proxy"]
            R["React Frontend"]
            F["FastAPI Backend"]
            DB[("PostgreSQL<br/>+ pgvector")]
        end
    end

    GEM["Google Gemini API"]

    U -->|"HTTP"| N
    N --> R
    N -->|"API Requests"| F
    R -->|"User Interactions"| N
    F <-->|"SQL / Vector Search"| DB
    F <-->|"Embeddings / LLM"| GEM
</mermaid>
```
