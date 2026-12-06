from pathlib import Path
from app.models.user import User
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.core.database import SessionLocal
from app.services.document_processor import process_document


db = SessionLocal()

try:
    file_path = Path(
        "uploads/e38fb916-36b3-4b2f-b72d-75c7e9d062fe.pdf"
    )

    total_chunks = process_document(
        file_path=file_path,
        document_id=4,
        db=db
    )

    print(f"Successfully processed document!")
    print(f"Total chunks stored: {total_chunks}")

except Exception as e:
    db.rollback()
    print(f"Processing failed: {e}")

finally:
    db.close()