
from pypdf import PdfReader
from pathlib import Path


def extract_text(file_path: Path) -> list[dict]:
    reader = PdfReader(file_path)

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text and text.strip():
            extracted_pages.append({
                "page_number": page_number,
                "content": text
            })

    return extracted_pages
