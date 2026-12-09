
import json
from pathlib import Path

from docling.document_converter import DocumentConverter

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_FILE = DATA_DIR / "chunks.json"

MAX_CHUNK_SIZE = 1000

converter = DocumentConverter()


def split_text(text, max_size):
    """Split text while preserving paragraph boundaries where possible."""
    paragraphs = text.split("\n")
    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        if len(paragraph) > max_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            for i in range(0, len(paragraph), max_size):
                chunks.append(paragraph[i:i + max_size])

        elif len(current_chunk) + len(paragraph) + 1 <= max_size:
            current_chunk += ("\n" if current_chunk else "") + paragraph

        else:
            chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def create_chunks():
    all_chunks = []

    for pdf_file in sorted(DATA_DIR.glob("*.pdf")):
        print(f"\nProcessing: {pdf_file.name}")

        doc = converter.convert(pdf_file).document

        current_section = "General"
        page_content = {}

        for item, level in doc.iterate_items():
            item_type = type(item).__name__

            if item_type == "SectionHeaderItem":
                current_section = item.text.strip()
                continue

            text = getattr(item, "text", "")

            if item_type == "TableItem":
                text = item.export_to_markdown(doc=doc)

            if not text or not text.strip():
                continue

            if item_type == "TextItem" and len(text.strip()) < 50:
                continue

            provenance = getattr(item, "prov", [])
            pages = sorted(set(p.page_no for p in provenance))

            if not pages:
                continue

            for page in pages:
                key = (page, current_section)
                page_content.setdefault(key, []).append(text.strip())

        chunk_number = 1

        for (page, section), items in page_content.items():
            combined_text = "\n".join(items)

            for part in split_text(combined_text, MAX_CHUNK_SIZE):
                all_chunks.append({
                    "chunk_id": f"{pdf_file.stem}_{chunk_number}",
                    "text": part,
                    "document": pdf_file.name,
                    "page": page,
                    "section": section
                })

                chunk_number += 1

        print(f"Processed: {pdf_file.name}")

    OUTPUT_FILE.write_text(
        json.dumps(all_chunks, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"\nTotal chunks created: {len(all_chunks)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    create_chunks()
