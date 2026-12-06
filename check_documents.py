from pathlib import Path

from app.core.database import SessionLocal
from app.models.user import User
from app.models.document import Document
from app.models.document_chunk import DocumentChunk

db = SessionLocal()

try:
    print("DOCUMENT RECORDS:\n")

    documents = db.query(Document).all()

    for doc in documents:
        file_path = (
            Path("uploads") / doc.stored_filename
            if doc.stored_filename
            else None
        )

        chunk_count = (
            db.query(DocumentChunk)
            .filter(DocumentChunk.document_id == doc.id)
            .count()
        )

        print(f"Document ID: {doc.id}")
        print(f"Filename: {doc.filename}")
        print(f"Owner ID: {doc.owner_id}")
        print(f"Stored filename: {doc.stored_filename}")
        print(f"File exists: {file_path.is_file() if file_path else False}")
        print(f"Chunks: {chunk_count}")
        print("-" * 40)

    print("\nFILES IN UPLOADS:\n")

    for file in Path("uploads").glob("*.pdf"):
        print(f"{file.name} | Size: {file.stat().st_size} bytes")

finally:
    db.close()