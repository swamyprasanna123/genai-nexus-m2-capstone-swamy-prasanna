
import json
import sys
from helpdesk.pipeline import ask

if len(sys.argv) != 3:
    print("Usage: python run_questions.py <questions.json> <results.json>")
    sys.exit(1)

questions_file = sys.argv[1]
results_file = sys.argv[2]

with open(questions_file, "r", encoding="utf-8") as file:
    questions = json.load(file)

results = []

for question in questions:
    print("\nProcessing:", question["id"])
    print("Question:", question["question"])

    result = ask(question["question"])

    results.append({
        "id": question["id"],
        "answer": result["answer"],
        "sources": result["sources"],
        "dont_know": result["dont_know"]
    })

    print("Answer:", result["answer"])
    print("Don't know:", result["dont_know"])

with open(results_file, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)

print("\nAll questions processed.")
print("Results saved to:", results_file)
