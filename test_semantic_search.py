from app.core.database import SessionLocal
from app.services.search_service import search_similar_chunks

from app.models.user import User
from app.models.document import Document
from app.models.document_chunk import DocumentChunk


db = SessionLocal()

try:
    results = search_similar_chunks(
        query="What skills are required for a software developer?",
        user_id=3,
        db=db,
        limit=5
    )

    for result in results:
        print("\nFilename:", result["filename"])
        print("Document ID:", result["document_id"])
        print("Distance:", result["distance"])
        print("Content:", result["content"])

finally:
    db.close()