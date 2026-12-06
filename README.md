
# Campus Student Help Desk

## Project Overview

An AI-powered student help desk that answers academic and administrative questions using institutional PDF documents.

The system uses document processing, embeddings, vector search and Retrieval-Augmented Generation (RAG) to generate answers with document and page citations.

## Objectives

- Extract information from PDF documents.
- Process and split documents into meaningful chunks.
- Generate embeddings and store them in a vector database.
- Retrieve relevant information for student questions.
- Generate answers using Gemini.
- Provide source document and page references.
- Handle questions when information is unavailable.
- Evaluate retrieval and answer quality.

## Technology Stack

- Python
- Docling
- RapidOCR
- Gemini API
- Vector Database
- RAG

## Project Structure

```text
helpdesk/
eval/
ask.py
run_questions.py
requirements.txt
.env.example
.gitignore
README.md
```

## Installation

Installation instructions will be added as development progresses.

## Execution

Execution instructions will be added after implementing the pipeline.

## Evaluation

Evaluation results and experiments will be documented in eval/experiments.md.

## Security

API keys are stored in the local .env file.
Never commit .env or the data directory.
