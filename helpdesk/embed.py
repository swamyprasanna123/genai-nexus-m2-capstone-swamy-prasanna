import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

CHUNKS_FILE = DATA_DIR / "chunks.json"
DB_DIR = DATA_DIR / "chroma_db"

def load_chunks():
    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    print("Total chunks loaded:", len(chunks))
    return chunks

def generate_embeddings(chunks):
    model = SentenceTransformer("all-MiniLM-L6-v2")

    texts = [chunk["text"] for chunk in chunks]

    print("Generating embeddings...")
    embeddings = model.encode(texts, show_progress_bar=True)

    print("Embeddings generated:", len(embeddings))
    print("Vector dimensions:", len(embeddings[0]))

    return embeddings

def store_embeddings(chunks, embeddings):
    client = chromadb.PersistentClient(path=str(DB_DIR))

    try:
        client.delete_collection(name="campus_documents")
    except Exception:
            pass

    collection = client.create_collection(
        name="campus_documents",
        metadata={"hnsw:space": "cosine"}
    )

    collection.upsert(
        ids=[chunk["chunk_id"] for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        embeddings=embeddings.tolist(),
        metadatas=[
            {
                "clause": chunk["clause"],
                "document": chunk["document"],
                "page": chunk["page"],
                "section": chunk["section"],
                "document_type": chunk["document_type"],
                "document_date": chunk["document_date"],
                "effective_date": chunk["effective_date"],
                "replaces": chunk["replaces"]
            }
            for chunk in chunks
        ]
    )

    print("Total records stored:", collection.count())

def main():
    chunks = load_chunks()
    embeddings = generate_embeddings(chunks)
    store_embeddings(chunks, embeddings)


if __name__ == "__main__":
    main()