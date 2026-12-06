from pathlib import Path

from app.services.pdf_processor import extract_text
from app.services.text_splitter import split_text
from app.services.embedding_service import embed_chunks

file_path = Path(r"uploads/7950fc4d-bff0-4977-97d6-d93c439f5a98.pdf")

text = extract_text(file_path)

chunks = split_text(text)

vectors = embed_chunks(chunks)

print("Total chunks:", len(chunks))
print("Total vectors:", len(vectors))
print("Dimensions:", len(vectors[0]))
print("First vector:", vectors[0][:10])

for i, chunk in enumerate(chunks[:3]):
    print(f"\n--- Chunk {i + 1} ---")
    print(chunk)




