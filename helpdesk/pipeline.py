
import os
from dotenv import load_dotenv
from google import genai
from helpdesk.retrieve import retrieve

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"


def ask(question):
    # Retrieve relevant chunks
    chunks = retrieve(question, top_k=5)

    if not chunks:
        return {
            "answer": "I don't know based on the available documents.",
            "sources": [],
            "dont_know": True
        }

    print("Retrieved chunks:", len(chunks))

    # Build document context
    context = ""

    for chunk in chunks:
        context += (
            f"\nDocument: {chunk['document']}\n"
            f"Page: {chunk['page']}\n"
            f"Clause: {chunk['clause']}\n"
            f"Content: {chunk['text']}\n"
        )

    prompt = f"""
You are the Campus Student Help Desk assistant for
Northfield Institute of Technology.

Answer the student's question using ONLY the information
provided in the document context below.

Rules:
1. Do not use outside knowledge.
2. If a newer circular replaces an older regulation,
   follow the newer circular.
3. If only part of a clause is replaced, use the new
   wording for that part and retain the unchanged content.
4. Include document name and page number as citations.
5. If the answer is not available in the context,
   clearly say you don't know.
6. When the question mentions an exact clause number,
   first look for a retrieved chunk with that exact clause.
   If it exists, use its content to answer.
7. If the question asks whether a specific application,
   request or individual decision will be approved,
   and the documents cannot establish that outcome,
   begin your answer with "I DON'T KNOW:".
   You may still explain the relevant general policy.
8. When a question asks for a monetary amount or percentage,
   calculate the exact amount using the retrieved document
   values whenever possible. Include both the percentage
   and the calculated amount in the answer.

Document Context:
{context}

Student Question:
{question}
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        answer = response.text.strip()

        print("Gemini response generated successfully.")

    except Exception as error:
        print("Gemini API error:", error)

        return {
            "answer": "The help desk is temporarily unavailable. Please try again later.",
            "sources": [],
            "dont_know": False
        }

    # Detect whether the system cannot determine the answer
    answer_lower = answer.lower()

    dont_know = (
        answer_lower.startswith("i don't know")
        or answer_lower.startswith("i do not know")
        or answer_lower.startswith("i cannot determine")
        or answer_lower.startswith("i can't determine")
        or answer_lower.startswith("i am sorry") and (
            "do not contain" in answer_lower
            or "does not contain" in answer_lower
            or "not provided in the documents" in answer_lower
            or "not available in the documents" in answer_lower
        )
    )

    # Collect unique document sources
    sources = []

    for chunk in chunks:
        source = {
            "doc": chunk["document"],
            "page": chunk["page"]
        }

        if source not in sources:
            sources.append(source)

    return {
    "answer": answer,
    "sources": sources,
    "dont_know": dont_know
}