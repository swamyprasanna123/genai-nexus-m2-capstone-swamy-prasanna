from pathlib import Path
from docling.document_converter import DocumentConverter

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

OUTPUT_DIR = DATA_DIR / "extracted"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

converter = DocumentConverter()

for pdf_file in sorted(DATA_DIR.glob("*.pdf")):

    print(f"\nProcessing: {pdf_file.name}")

    result = converter.convert(pdf_file)

    markdown_text = result.document.export_to_markdown()

    output_file = OUTPUT_DIR / f"{pdf_file.stem}.md"

    output_file.write_text(markdown_text, encoding="utf-8")

    print(f"Saved: {output_file.name}")

print("\nAll PDFs processed successfully!")