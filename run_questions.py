
import json
import os
import sys
from helpdesk.pipeline import ask

if len(sys.argv) != 3:
    print("Usage: python run_questions.py <questions.json> <results.json>")
    sys.exit(1)

questions_file = sys.argv[1]
results_file = sys.argv[2]

with open(questions_file, "r", encoding="utf-8") as file:
    questions = json.load(file)

# Load previously saved results, if available
if os.path.exists(results_file):
    with open(results_file, "r", encoding="utf-8") as file:
        old_results = json.load(file)
else:
    old_results = []

results_by_id = {r["id"]: r for r in old_results}

for question in questions:
    question_id = question["id"]

    # Skip only questions that were successfully processed
    previous = results_by_id.get(question_id)

    if (
        previous
        and not previous.get("api_error", False)
        and previous.get("answer") != "The help desk is temporarily unavailable. Please try again later."
    ):
        print(f"\nSkipping {question_id}: already completed.")
        continue

    print("\nProcessing:", question_id)
    print("Question:", question["question"])

    result = ask(question["question"])

    api_error = (
        result["answer"]
        == "The help desk is temporarily unavailable. Please try again later."
        and not result["dont_know"]
    )

    results_by_id[question_id] = {
        "id": question_id,
        "answer": result["answer"],
        "sources": result["sources"],
        "dont_know": result["dont_know"],
        "api_error": api_error
    }

    # Save immediately after each question
    results = [
        results_by_id[q["id"]]
        for q in questions
        if q["id"] in results_by_id
    ]

    with open(results_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("Answer:", result["answer"])
    print("API error:", api_error)
    print("Don't know:", result["dont_know"])
    print("Progress saved.")

# Final summary
failed = sum(
    results_by_id[q["id"]].get("api_error", False)
    for q in questions
    if q["id"] in results_by_id
)

completed = sum(
    1
    for q in questions
    if q["id"] in results_by_id
    and not results_by_id[q["id"]].get("api_error", False)
)
print("\nEvaluation processing finished.")
print("Completed questions:", completed)
print("API failures:", failed)
print("Results saved to:", results_file)
