from app.core.database import SessionLocal

from app.models.user import User
from app.models.document import Document
from app.models.document_chunk import DocumentChunk

from app.services.rag_service import answer_question

db = SessionLocal()

try:
    result = answer_question(
        query="What is the project's objective in brief?",
        user_id=3,
        db=db
    )

    print("\nAI Answer:")
    print(result["answer"])

    print("\nSources:")
    for source in result["sources"]:
        print(
            f"- {source['filename']} "
            f"(Distance: {source['distance']:.4f})"
        )

finally:
    db.close()