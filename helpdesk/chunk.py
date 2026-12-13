
import json
import re
import gc
from pathlib import Path
from docling.document_converter import DocumentConverter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_FILE = DATA_DIR / "chunks.json"

MAX_CHUNK_SIZE = 1000

DOCUMENT_METADATA = {
    "nfit_academic_regulations_r2024.pdf": {
        "document_type": "regulation",
        "document_date": "2024-05-14",
        "replaces": ""
    },
    "nfit_fee_and_refund_policy_2026-27.pdf": {
        "document_type": "policy",
        "document_date": "2026-04-01",
        "replaces": ""
    },
    "circular_AC-07-2026_attendance.pdf": {
        "document_type": "circular",
        "document_date": "2026-06-02",
        "effective_date": "2026-07-20",
        "replaces": "clause 3.1; clause 3.3; first sentence of clause 3.5"
    },
    "circular_EX-03-2026_examinations.pdf": {
        "document_type": "circular",
        "document_date": "2026-11-10",
        "replaces": "clauses 7.2 and 7.3"
    }
}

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

    pdf_files = sorted(DATA_DIR.glob("*.pdf"))

    # Start a fresh output file
    OUTPUT_FILE.write_text("[]", encoding="utf-8")

    for pdf_file in pdf_files:
        print(f"\nProcessing: {pdf_file.name}")

        result = converter.convert(pdf_file)
        doc = result.document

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

            # Identify numbered clauses such as 3.1, 3.2 and 7.1
            clause_match = re.match(
                r"^\s*(?:[-*]\s*)?(\d+(?:\.\d+)+)\s+",
                text.strip()
            )

            marker = getattr(item, "marker", "") or ""

            clause = (
                marker
                if re.fullmatch(r"\d+(?:\.\d+)+", marker)
                else ""
            )

            provenance = getattr(item, "prov", [])
            pages = sorted(set(p.page_no for p in provenance))

            if not pages:
                continue

            for page in pages:
                key = (page, current_section, clause)
                page_content.setdefault(key, []).append(text.strip())

        doc_metadata = DOCUMENT_METADATA[pdf_file.name]

        # Continue chunk numbering across documents
        existing_count = len(all_chunks)
        chunk_number = 1

        for (page, section, clause), items in page_content.items():
            combined_text = "\n".join(items)

            for part in split_text(combined_text, MAX_CHUNK_SIZE):
                all_chunks.append({
                    "chunk_id": f"{pdf_file.stem}_{chunk_number}",
                    "text": part,
                    "document": pdf_file.name,
                    "page": page,
                    "section": section,
                    "clause": clause,
                    "document_type": doc_metadata["document_type"],
                    "document_date": doc_metadata["document_date"],
                    "effective_date": doc_metadata.get("effective_date", ""),
                    "replaces": doc_metadata["replaces"]
                })

                chunk_number += 1

        # Save completed PDF chunks immediately
        OUTPUT_FILE.write_text(
            json.dumps(all_chunks, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

        print(f"Processed: {pdf_file.name}")
        print(f"Total chunks saved so far: {len(all_chunks)}")

        # Release document memory before processing next PDF
        del doc
        del result
        del page_content
        gc.collect()

    print(f"\nTotal chunks created: {len(all_chunks)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    create_chunks()
