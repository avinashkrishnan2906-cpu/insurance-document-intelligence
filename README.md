# Insurance Document Intelligence

A hands-on Applied AI / AI Automation Engineering learning project. Build a reusable
post-download document processing system, starting with one synthetic PDF and an
existing local PostgreSQL instance. The downloader is deliberately reserved for later.

## Current state

The local pipeline converts the synthetic PDF to Markdown and JSON with Docling,
splits the structured document into chunks, and generates 384-dimensional
embeddings with Sentence Transformers. PostgreSQL storage, retrieval, RAG, the API,
and downloader integration are planned.

## Project layout

```text
insurance-document-intelligence/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── docs/
│   ├── PROJECT_CONTEXT.md
│   ├── NEW_CHAT_PROMPT.txt
│   └── LEARNING_LOG.md
├── src/
│   └── document_intelligence/
│       ├── __init__.py
│       ├── document_download/           # reserved; no code yet
│       ├── document_processing/
│       │   ├── __init__.py
│       │   ├── parsing/                # Docling conversion
│       │   ├── chunking/               # structure-aware chunking
│       │   ├── embeddings/            # Sentence Transformers
│       │   ├── storage/               # PostgreSQL + pgvector
│       │   ├── retrieval/             # similarity search
│       │   └── rag/                   # retrieval + LLM generation
│       ├── api/                        # FastAPI, later
│       └── workflows/                  # agent orchestration, later
├── data/
│   ├── downloads/                      # local files only, ignored by Git
│   ├── processed/                      # generated Markdown and JSON
│   ├── chunks/                         # generated text chunks
│   └── embeddings/                     # generated vectors
├── tests/
│   ├── fixtures/
│   │   ├── sample_insurance_notice.pdf
│   │   └── expected_results.json
│   ├── unit/
│   └── integration/
└── logs/                               # ignored by Git
```

Git cannot track empty directories, so placeholder directories contain a zero-byte
`.gitkeep` file. No downloader implementation belongs in the initial milestone.

## First test document

`tests/fixtures/sample_insurance_notice.pdf` is a fictional, text-selectable,
two-page PDF. Its first page contains a mock cancellation notice, including a
policy number with leading zeros and a small table. Page 2 contains mock workflow
guidance to support retrieval and later RAG tests. It is not an actual notice or
client procedure.

`tests/fixtures/expected_results.json` is the answer key for extraction and
retrieval tests. Do not feed it into the retrieval index, which would leak the
expected answers into the evaluation. Only index the sample PDF.

## Start locally (Windows / PowerShell)

Clone the repository and run these commands from the project root. The project
uses Python 3.13. The first pipeline run downloads the Docling and Hugging Face
model files.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/document_intelligence/document_processing/parsing/convert_sample.py
.\.venv\Scripts\python.exe src/document_intelligence/document_processing/chunking/chunk_document.py
.\.venv\Scripts\python.exe src/document_intelligence/document_processing/embeddings/embed_chunks.py
```

Run the integration tests after generating the chunks.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests/integration -v
```

The pipeline runs locally without a database or API key. Keep real client
documents, credentials, production logs, and generated document outputs out of Git.

## Learning sequence

1. Environment and one PDF conversion with Docling.
2. Inspect the Docling object, export Markdown and JSON, and preserve headings.
3. Use a tokenizer-aware chunker and inspect source/page metadata.
4. Generate and examine 384-dimensional embeddings locally.
5. Connect to a dedicated development PostgreSQL database, enable pgvector, create a table.
6. Insert one document's chunks and verify the rows and vector dimensions.
7. Embed search queries with the same model and test cosine similarity.
8. Evaluate exact field extraction and retrieval using the fixture's expected results.
9. Learn LangChain on the existing retrieval flow, then add grounded LLM answers (RAG).
10. Add API, tests, observability, deployment, and only later appropriate agent workflows.
11. Add multiple documents and integrate the existing downloading workflow.

Read `docs/PROJECT_CONTEXT.md` for the complete handoff and learning contract.
Paste `docs/NEW_CHAT_PROMPT.txt` into the new conversation. Update
`docs/LEARNING_LOG.md` after verified milestones.
