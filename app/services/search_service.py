
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.services.embedding_service import embed_query


def search_similar_chunks(
    query: str,
    user_id: int,
    conversation_id: int,
    db: Session,
    limit: int = 5
):
    query_embedding = embed_query(query)

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    results = (
        db.query(
            DocumentChunk,
            Document.filename,
            distance.label("distance")
        )
        .join(
            Document,
            DocumentChunk.document_id == Document.id
        )
        .filter(
            Document.owner_id == user_id,
            Document.conversation_id == conversation_id
        )
        .filter(distance <= 0.38)
        .order_by(distance)
        .limit(limit)
        .all()
    )

    return [
        {
            "document_id": chunk.document_id,
            "filename": filename,
            "page_number": chunk.page_number,
            "content": chunk.content,
            "distance": distance
        }
        for chunk, filename, distance in results
    ]
