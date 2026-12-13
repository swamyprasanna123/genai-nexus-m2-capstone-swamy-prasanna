
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from helpdesk.pipeline import ask

TEST_FILE = PROJECT_ROOT / "eval" / "test_set.json"
RESULT_FILE = PROJECT_ROOT / "eval" / "test_results.json"


def check_answer(answer, must_include):
    answer = answer.lower()

    for alternatives in must_include:
        if not any(term.lower() in answer for term in alternatives):
            return False

    return True


def check_sources(actual_sources, expected_sources):
    for expected in expected_sources:
        if expected not in actual_sources:
            return False

    return True


with open(TEST_FILE, "r", encoding="utf-8") as file:
    test_questions = json.load(file)

results = []

for item in test_questions:
    print("\nProcessing:", item["id"])
    print("Question:", item["question"])

    response = ask(item["question"])

    if item["kind"] == "decline":
        correct = None
        source_correct = None
        declined = response["dont_know"]

    else:
        correct = (
            not response["dont_know"]
            and check_answer(
                response["answer"],
                item["must_include"]
            )
        )

        source_correct = check_sources(
            response["sources"],
            item["sources"]
        )

        declined = None

    result = {
        "id": item["id"],
        "answer": response["answer"],
        "sources": response["sources"],
        "dont_know": response["dont_know"],
        "correct": correct,
        "source_correct": source_correct,
        "declined": declined
    }

    results.append(result)

    print("Correct:", correct)
    print("Source correct:", source_correct)
    print("Declined:", declined)


with open(RESULT_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)

document_questions = [
    r for r in results if r["correct"] is not None
]

decline_questions = [
    r for r in results if r["declined"] is not None
]

answer_accuracy = (
    sum(r["correct"] for r in document_questions)
    / len(document_questions) * 100
)

source_accuracy = (
    sum(r["source_correct"] for r in document_questions)
    / len(document_questions) * 100
)

refusal_accuracy = (
    sum(r["declined"] for r in decline_questions)
    / len(decline_questions) * 100
)

print("\n========== EVALUATION SUMMARY ==========")
print(f"Answer accuracy: {answer_accuracy:.2f}%")
print(f"Source accuracy: {source_accuracy:.2f}%")
print(f"Refusal accuracy: {refusal_accuracy:.2f}%")
print("Results saved to:", RESULT_FILE)
