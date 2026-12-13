
# Retrieval Experiments

## Experiment 1: Exact Clause Metadata Retrieval

### Objective
Improve retrieval accuracy for questions that refer to a specific regulation clause number.

### Problem
The original retrieval system relied on semantic similarity using the all-MiniLM-L6-v2 embedding model.

When testing the question:

"What does clause 4.3 of the regulations say?"

The semantic retrieval returned unrelated clauses such as 12.1, 3.2, 3.5 and 3.6. It failed to retrieve the required clause 4.3.

### Hypothesis
Adding an exact metadata lookup for clause numbers will improve retrieval when students ask questions using specific clause references.

### Method
1. Extract the clause number from the student's question using a regular expression.
2. Search ChromaDB metadata using the exact clause number.
3. Combine exact-match results with semantic search results.
4. Remove duplicate chunks.
5. Apply the existing reranking and circular-precedence filtering.

### Before Experiment

- Retrieval method: Semantic search only.
- Query: "What does clause 4.3 of the regulations say?"
- Result: Clause 4.3 was not retrieved.
- Retrieved results included unrelated clauses.

### After Experiment

- Retrieval method: Semantic search + exact metadata lookup.
- Query: "What does clause 4.3 of the regulations say?"
- Result: Clause 4.3 was successfully retrieved.
- Document: nfit_academic_regulations_r2024.pdf
- Page: 1
- Retrieved content: At least 24 out of 60 in the ESE and at least 50 out of 100 in total.

### Full Pipeline Verification

After updating the retrieval system, the RAG pipeline successfully generated the correct answer:

- Minimum ESE marks: 24 out of 60.
- Minimum total marks: 50 out of 100.
- Source citation: Academic Regulations R2024, page 1.
- dont_know: false.

### Conclusion

The experiment demonstrated that semantic search alone may fail for exact clause-number queries. Combining semantic retrieval with exact metadata filtering improved clause retrieval and enabled the RAG pipeline to answer the question correctly.

## Evaluation Limitations

The official sample evaluation was run before the latest retrieval and prompt improvements. Its baseline score was 22.5 out of 50.

A complete post-improvement evaluation is pending because the Gemini Free Tier daily request quota was exhausted. Final before-and-after scores will be recorded after the quota becomes available.
