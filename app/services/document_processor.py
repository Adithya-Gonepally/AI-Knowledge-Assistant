from pathlib import Path

from app.services.pdf_processor import extract_text
from app.services.text_splitter import split_text
from app.services.embedding_service import embed_chunks
from app.models.document_chunk import DocumentChunk


def process_document(file_path: Path, document_id: int, db):
    extracted_pages = extract_text(file_path)

    if not extracted_pages:
        raise ValueError("No readable text found in PDF")

    chunks = split_text(extracted_pages)

    if not chunks:
        raise ValueError("No chunks generated from PDF")

    chunk_contents = [
        chunk["content"]
        for chunk in chunks
    ]

    embeddings = embed_chunks(chunk_contents)

    if len(chunks) != len(embeddings):
        raise ValueError("Chunk and embedding counts do not match")

    chunk_records = []

    for chunk, embedding in zip(chunks, embeddings):
        chunk_record = DocumentChunk(
            document_id=document_id,
            page_number=chunk["page_number"],
            content=chunk["content"],
            embedding=embedding
        )

        chunk_records.append(chunk_record)

    db.add_all(chunk_records)
    db.commit()

    return len(chunk_records)