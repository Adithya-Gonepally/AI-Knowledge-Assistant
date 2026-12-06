from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.core.database import settings


embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=settings.GEMINI_API_KEY,
    task_type="RETRIEVAL_DOCUMENT",
    output_dimensionality=768
)

query_embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=settings.GEMINI_API_KEY,
    task_type="RETRIEVAL_QUERY",
    output_dimensionality=768
)

def embed_query(query: str) -> list[float]:
    embedding = query_embedding_model.embed_query(query)

    return embedding

def embed_chunks(chunks: list[str]) -> list[list[float]]:
    embeddings = embedding_model.embed_documents(chunks)

    return embeddings