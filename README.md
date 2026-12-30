Video link - https://drive.google.com/file/d/1_hjEGip2ytg7H96YinfaWv7iUVHp--b6/view?usp=sharing


# Campus Student Help Desk

## Project Overview

An AI-powered, terminal-based student help desk for Northfield Institute of Technology.

The application uses Retrieval-Augmented Generation (RAG) to answer student questions using institutional PDF documents. Answers include source document names and page numbers. If the documents do not contain sufficient information, the system indicates that it does not know.

## Objectives

- Extract information from institutional PDF documents.
- Split extracted content into meaningful chunks.
- Generate embeddings and store them in ChromaDB.
- Retrieve relevant document chunks using semantic and exact clause search.
- Generate answers using the Gemini API.
- Provide source document and page references.
- Handle unsupported questions appropriately.
- Evaluate answer accuracy and source retrieval.

## Technology Stack

- Python 3.12
- Docling for PDF extraction
- Sentence Transformers (`all-MiniLM-L6-v2`) for embeddings
- ChromaDB for vector storage
- Google Gemini API for answer generation
- Python dotenv for environment configuration

## Project Structure

```text
helpdesk/
    extract.py
    chunk.py
    embed.py
    retrieve.py
    generate.py
    pipeline.py

eval/
    sample_questions.json
    experiments.md

ask.py
run_questions.py
score.py
requirements.txt
.env.example
.gitignore
README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/swamyprasanna123/genai-nexus-m2-capstone-swamy-prasanna.git
cd genai-nexus-m2-capstone-swamy-prasanna
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Copy the example environment file:

```bash
cp .env.example .env
```

Add your Gemini API key to `.env`:

```text
GEMINI_API_KEY=your_api_key_here
```

Never commit the `.env` file or expose your API key.

## Document Processing

The project processes institutional PDF documents through the following stages:

1. Extract PDF content using Docling.
2. Split extracted content into meaningful chunks.
3. Generate embeddings for each chunk.
4. Store chunks and metadata in ChromaDB.
5. Retrieve relevant chunks for student questions.

Run the processing scripts in order:

```bash
python -m helpdesk.extract
python -m helpdesk.chunk
python -m helpdesk.embed
```

Run document processing when the source PDFs need to be indexed or re-indexed.

## Execution

Start the terminal-based help desk:

```bash
python ask.py
```

The application retrieves relevant document content and generates an answer with source references.

## Evaluation

Run the sample questions:

```bash
python run_questions.py eval/sample_questions.json eval/results.json
```

Calculate the evaluation score:

```bash
python score.py eval/sample_questions.json eval/results.json
```

Evaluation results and experiment comparisons are documented in `eval/experiments.md`.

## Security

- Store API keys only in the local `.env` file.
- Never commit `.env`, `.venv/`, or `data/`.
- Use `.env.example` only for placeholder configuration.
- Do not expose API keys in source code or GitHub.

## Limitations

- Answers depend on the information available in the indexed documents.
- Answer generation requires Gemini API availability and remaining free-tier quota.
- Retrieval quality depends on document extraction, chunking and embedding quality.
