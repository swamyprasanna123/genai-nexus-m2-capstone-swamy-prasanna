
from pathlib import Path
import re
import chromadb
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_DIR = DATA_DIR / "chroma_db"

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "campus_documents"


def load_collection():
    client = chromadb.PersistentClient(path=str(DB_DIR))

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    print("Connected to collection", collection.name)
    print("Total stored chunks", collection.count())

    return collection


def load_model():
    model = SentenceTransformer(MODEL_NAME)
    print("Embedding model loaded:", MODEL_NAME)
    return model


def create_query_embedding(model, question):
    embedding = model.encode(question)
    return embedding


def retrieve_chunks(collection, embedding, top_k=3):
    results = collection.query(
        query_embeddings=[embedding.tolist()],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )
    return results


def retrieve_exact_clause(collection, question):
    match = re.search(
        r"\bclause\s+(\d+(?:\.\d+)+)\b",
        question,
        re.IGNORECASE
    )

    if not match:
        return []

    clause_number = match.group(1)

    results = collection.get(
        where={"clause": clause_number},
        include=["documents", "metadatas"]
    )

    exact_chunks = []

    for text, metadata in zip(
        results["documents"],
        results["metadatas"]
    ):
        exact_chunks.append({
            "document_type": metadata["document_type"],
            "document_date": metadata["document_date"],
            "effective_date": metadata["effective_date"],
            "replaces": metadata["replaces"],
            "text": text,
            "document": metadata["document"],
            "page": metadata["page"],
            "section": metadata["section"],
            "clause": metadata.get("clause", ""),
            "distance": 0.0
        })

    return exact_chunks


def format_results(results):
    retrieved_chunks = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        retrieved_chunks.append({
            "document_type": metadata["document_type"],
            "document_date": metadata["document_date"],
            "effective_date": metadata["effective_date"],
            "replaces": metadata["replaces"],
            "text": text,
            "document": metadata["document"],
            "page": metadata["page"],
            "section": metadata["section"],
            "clause": metadata.get("clause", ""),
            "distance": distance
        })

    return retrieved_chunks


def retrieve_tuition_fee_chunk(collection):
    results = collection.get(
        where={
            "$and": [
                {"document": "nfit_fee_and_refund_policy_2026-27.pdf"},
                {"section": "1. Fees for each semester (B.Tech)"}
            ]
        },
        include=["documents", "metadatas"]
    )

    tuition_chunks = []

    for text, metadata in zip(results["documents"], results["metadatas"]):
        tuition_chunks.append({
            "document_type": metadata["document_type"],
            "document_date": metadata["document_date"],
            "effective_date": metadata["effective_date"],
            "replaces": metadata["replaces"],
            "text": text,
            "document": metadata["document"],
            "page": metadata["page"],
            "section": metadata["section"],
            "clause": metadata.get("clause", ""),
            "distance": 0.0
        })

    return tuition_chunks

    results = collection.get(
        where={
            "$and": [
                {
                    "document":
                    "nfit_fee_and_refund_policy_2026-27.pdf"
                },
                {"clause": "2.1"}
            ]
        },
        include=["documents", "metadatas"]
    )

    tuition_chunks = []

    for text, metadata in zip(
        results["documents"],
        results["metadatas"]
    ):
        tuition_chunks.append({
            "document_type": metadata["document_type"],
            "document_date": metadata["document_date"],
            "effective_date": metadata["effective_date"],
            "replaces": metadata["replaces"],
            "text": text,
            "document": metadata["document"],
            "page": metadata["page"],
            "section": metadata["section"],
            "clause": metadata.get("clause", ""),
            "distance": 0.0
        })

    return tuition_chunks


def rerank_chunks(chunks, question):
    question_words = set(question.lower().split())

    for chunk in chunks:
        text = chunk["text"].lower()

        matching_words = sum(
            1 for word in question_words
            if word in text
        )

        chunk["relevance_score"] = matching_words

    return sorted(
        chunks,
        key=lambda chunk: (
            -chunk["relevance_score"],
            chunk["document_type"] != "circular",
            chunk["distance"]
        )
    )


def get_superseded_clauses(chunks):
    superseded = set()

    for chunk in chunks:
        if chunk["document_type"] != "circular":
            continue

        replacements = chunk["replaces"].lower()

        clause_numbers = re.findall(
            r"\bclauses?\s+(\d+(?:\.\d+)+)",
            replacements
        )

        for clause in clause_numbers:
            if f"first sentence of clause {clause}" in replacements:
                continue

            superseded.add(clause)

        additional = re.findall(
            r"\band\s+(\d+(?:\.\d+)+)",
            replacements
        )

        superseded.update(additional)

    return superseded


def filter_superseded_chunks(chunks):
    superseded = get_superseded_clauses(chunks)
    filtered_chunks = []

    for chunk in chunks:
        is_old_regulation = (
            chunk["document_type"] == "regulation"
        )

        clause = chunk["clause"]

        if is_old_regulation and clause in superseded:
            continue

        if is_old_regulation and clause == "3.5":
            text = chunk["text"]

            text = re.sub(
                r"A student whose attendance in a course is below 65%, or who is not granted condonation, is detained in that course\.\s*",
                "",
                text
            )

            chunk["text"] = text

        filtered_chunks.append(chunk)

    return filtered_chunks


def retrieve(question, top_k=3):
    collection = load_collection()
    model = load_model()

    embedding = create_query_embedding(model, question)

    results = retrieve_chunks(
        collection,
        embedding,
        top_k
    )

    retrieved_chunks = format_results(results)

    # Retrieve exact clause chunks when requested.
    exact_chunks = retrieve_exact_clause(
        collection,
        question
    )

    retrieved_chunks.extend(exact_chunks)

    # Retrieve tuition details for tuition refund questions.
    question_lower = question.lower()

    if (
        "tuition" in question_lower
        and any(
            keyword in question_lower
            for keyword in ["refund", "withdraw", "get back"]
        )
    ):
        tuition_chunks = retrieve_tuition_fee_chunk(
            collection
        )

        retrieved_chunks.extend(tuition_chunks)

    # Remove duplicate chunks.
    unique_chunks = {}

    for chunk in retrieved_chunks:
        key = (
            chunk["document"],
            chunk["page"],
            chunk["clause"],
            chunk["text"]
        )

        unique_chunks[key] = chunk

    retrieved_chunks = list(unique_chunks.values())

    # Rerank retrieved chunks.
    retrieved_chunks = rerank_chunks(
        retrieved_chunks,
        question
    )

    # Remove outdated regulatory clauses.
    retrieved_chunks = filter_superseded_chunks(
        retrieved_chunks
    )

    return retrieved_chunks


if __name__ == "__main__":

    question = (
        "If I withdraw from the institute in the third week "
        "of classes, how much of my tuition fee do I get back?"
    )

    results = retrieve(question, top_k=5)

    for result in results:
        print("\nDocument:", result["document"])
        print("Page:", result["page"])
        print("Section:", result["section"])
        print("Clause:", result["clause"])
        print("Distance:", result["distance"])
        print("Text:", result["text"])
        print("Document Type:", result["document_type"])
        print("Document Date:", result["document_date"])
        print("Effective Date:", result["effective_date"])
        print("Replaces:", result["replaces"])
