
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(pages: list[dict]) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    all_chunks = []

    for page in pages:
        chunks = splitter.split_text(page["content"])

        for chunk in chunks:
            all_chunks.append({
                "page_number": page["page_number"],
                "content": chunk
            })

    return all_chunks
