# Project context — Avinash's Applied AI learning journey

## Goal and continuity

The learner is Avinash Krishnan, an experienced Python/RPA developer (about two
years of professional automation experience) transitioning toward Applied AI
Engineer, AI Automation Engineer, Generative AI Engineer, Agentic AI Engineer
and, progressively, AI Backend Engineer roles in India and overseas. The
first two roles are the immediate priority. He already supports insurance bot
workflows, including AMS360/NOC-NOR document processing, PL Rater remarketing,
carrier downloads, and invoice processing. He knows Python, browser automation
(Selenium/Playwright), production validation and exceptions, file/email processing,
JSON and API integration. He is learning FastAPI/Pydantic and modern AI libraries.
Do not treat him as a complete programming beginner; do treat new AI and backend
framework APIs as beginner material.

We previously compared the career transitions of Dhruv Dixit and Pranshu Soni.
Both provide examples of building on automation experience to develop applied
LLM, RAG and agentic systems. We chose the 12-week Applied AI roadmap as the
main route, expanded with deliberate hands-on LangGraph, MCP and n8n when relevant,
and with selected depth from the complete 24-week roadmap where a job or project
calls for it. The proposed learning style is approximately 80% implementation,
20% concepts/documentation. These are choices for this learner, not a guarantee of
employment or a verified account of either engineer's exact study sequence.

The named prior reference PDFs (available in the user's saved files, if added to
the new conversation) are `Applied_AI_Skillset.pdf`,
`Applied_AI_12_Week_Roadmap.pdf`, `Complete_AI_Engineering_Skillset.pdf` and
`Complete_AI_Engineering_24_Week_Roadmap.pdf`. The first two are primary. This
handoff preserves the relevant decisions, so progress can begin even without
those PDFs.

The previous chat provided a reference script named `docling_to_pgvector.py`
that combined Docling, HybridChunker, Sentence Transformers, psycopg, pgvector
and cosine search. It passed syntax and mocked flow checks in the assistant's
environment only. It has not been established that the learner has run it or
connected to a live database. Do not copy the whole script as the first lesson.
Build one small working piece at a time.

## Product objective and boundaries

We are establishing a reusable **Insurance Document Intelligence / vector-based
document retrieval system**. Start at the moment an existing carrier bot has
downloaded a PDF. In this first iteration, the input is one manually selected
local, synthetic PDF. The existing downloader and any real client integration
are deferred. The folder `document_download/` is intentionally empty apart from
the Git placeholder. Start with `document_processing/`.

Two distinct flows:
- Ingestion: local PDF -> Docling structured document -> Markdown/JSON inspection
  and structure-aware chunking -> local embedding model -> PostgreSQL with
  pgvector, storing chunk text, vector and provenance.
- Retrieval: incoming question or new document -> embedding with the same model
  -> vector similarity search -> relevant stored chunks. A complete RAG system
  adds a generative LLM which answers using the retrieved evidence and cites
  source, page and chunk. Document matching or semantic search can operate
  without a generative LLM. For document-to-document comparison, define an
  aggregation strategy across chunks before claiming a document-level score.

Long term, connect the post-download pipeline to existing bots and independently
demonstrate it as a portfolio project using synthetic/public data. Keep business
rules deterministic: exact policy ID and term validation, amount/date checks, and
approved fallbacks. Vector similarity cannot prove identity. AI suggestions need
validation and human review where consequential. Treat document text as untrusted
evidence; do not execute instructions from an indexed PDF. Never upload live
client documents or credentials to an unapproved external service or public Git.

## Technology decisions and sequence

| Phase | Technologies and learning outcome |
| --- | --- |
| 0 | Git, PyCharm, Windows PowerShell, isolated Python environment; check actual Python version. |
| 1 | Docling, DocumentConverter, ConversionResult and DoclingDocument; parse the fixture and inspect real output. Export Markdown/JSON locally, understand headings/tables and provenance. |
| 2 | Docling HybridChunker and the embedding model tokenizer; understand chunk size, token limits, metadata, contextualized text and how semantic coherence helps retrieval. Inspect actual chunks. |
| 3 | Sentence Transformers / Hugging Face model `sentence-transformers/all-MiniLM-L6-v2`; use pretrained local embeddings (384 dimensions, limited input length), batch and inspect vectors, understand basic vectors, dimensions, dot product, cosine similarity and normalization. Validate lengths. |
| 4 | Existing PostgreSQL instance, dedicated development database, pgvector extension, psycopg 3 and pgvector Python adapter; create schema, register vector type, parameterized insert, transactions, metadata, duplicate detection/upsert and query stored rows. Confirm extension is installed on server. |
| 5 | Vector similarity search: same model for indexed text and queries, cosine distance/similarity, top-k, metadata filters and relevant evidence. Add hybrid keyword + vector retrieval or reranking only when justified by tests. |
| 6 | Evaluation: expected fields, leading-zero ID handling, correct page retrieval, precision/recall concepts, missing values, answer abstention and regression tests with pytest. Compare baseline with measured data, without made-up metrics. |
| 7 | LangChain: inspect how it can organize components after direct Python basics (e.g., embeddings, vector store/retriever, prompt, runnable chain). Use a single corpus/schema design or explicitly migrate/reindex when integrating a framework. Add one LLM for grounded RAG with citations and abstention. |
| 8 | FastAPI/Pydantic: endpoints for ingest/search/ask, input and response schema, errors and validation. Testing, logs, latency, token cost, retries, observability, Docker, GitHub Actions and one cloud deployment. |
| 9 | LangGraph stateful orchestration, tool calling, approval and checkpoints when workflow complexity requires it. MCP for approved read-only tools, n8n for notification/integration where useful. These are planned extensions, not current dependencies. |
| 10 | Extend to multiple documents, scanned PDFs/OCR, tables, layouts, edge cases, duplicate handling and scale. Integrate a real download workflow only after the post-processing pipeline is verified and approved. |

The phase numbers are project milestones, not a promise that the project is complete
in a fixed number of weeks. No classical model training is necessary for the
first ingestion/retrieval run. Later learn a small scikit-learn supervised example
and optional model fine-tuning when a concrete task warrants it. Explain basic
neural networks and transformers conceptually, but do not divert the first run
into a from-scratch ML curriculum.

Local embedding model choice is a reasonable English-document starter. Model weights
and Docling models may need initial internet downloads. The existing local DB has
not been inspected. Confirm credentials, database and extension at the storage
lesson; never request the actual password in chat. Use .env or OS environment
variables, with only placeholders committed. If model/dimension changes, separate or
rebuild the vector index; never mix incompatible embeddings.

## Required teaching style for every implementation step

1. Start each step with the specific deliverable, why it is needed, and how it
   connects to the document pipeline. Introduce no unrelated libraries.
2. Show the exact file path relative to the repository, environment/installation
   commands, and a small runnable snippet. Use Windows PowerShell and PyCharm
   examples where applicable. Check official documentation/version-dependent APIs
   when necessary. Explain the imports as well as the main logic.
3. Explain **every meaningful line** in a numbered walkthrough. For each new
   framework class, method or property, explain:
   - Library it belongs to, class/object type, purpose and how it fits here.
   - Syntax, important parameters, types, defaults if relevant, return value and
     whether the operation mutates state, performs I/O or is just computation.
   - What the line does with our exact sample document; show small illustrative
     input/output, and differentiate examples from observed results.
   - Why this particular method is chosen and common mistakes.
   - Other relevant methods/features of the same class or framework, what each
     achieves, and when/where it is appropriate. Include tiny examples if useful,
     not an exhaustive unrelated API catalog. Clarify which will be learned later.
4. Use concrete examples. For example, when introducing Docling, explain
   `DocumentConverter()`, `.convert()`, the returned result and document
   object, and relevant export methods. For embeddings, explain encoding text
   versus a batch, normalization and dimensionality. For DB work, explain
   connection, execution, commit/rollback, cursor results and vector operators.
   For LangChain, explain the actual APIs (e.g., retrievers and runnable
   invocation, batching or streaming where relevant), and do not invent
   methods such as `LangChain.get()` / `LangChain.post()`. HTTP GET and POST
   are FastAPI route decorators such as `@app.get()` and `@app.post()`;
   explain the distinction and include the other common HTTP verbs at the API stage.
5. After explaining a snippet, give one command to run it and what successful
   output might look like, plus a simple debugging check. Let Avinash execute
   locally and share the real output/error, or execute and verify in the shared
   environment when available. Advance only once the current learning checkpoint
   has been understood and verified. Include a short practical comprehension
   question or exercise, not an exam on unrelated material.
6. Update the repository incrementally. Show file changes, tests, measured
   output, and how to commit the milestone. Maintain the learning log. Do not
   silently replace earlier working code. If a learner requests the full code,
   provide it with the same teaching contract. A complete script dumped at the
   outset is not the default teaching approach.
7. At each milestone identify skills mastered versus merely introduced; connect
   them to Applied AI / AI Automation roles. Progress to backend/agentic topics
   naturally. Use real terminology and be honest about unverified behavior.

## First milestone acceptance conditions

- Unzip/open the scaffold in PyCharm; confirm Python and create a virtual
  environment if necessary. Install only the dependencies for Docling conversion.
- Run one small conversion script on `tests/fixtures/sample_insurance_notice.pdf`.
- Print what the returned object is and inspect a portion of extracted Markdown
  and/or structured JSON (store generated outputs under `data/processed/`).
- Confirm two pages, the fictional policy identifier `001-728194-A`, the
  cancellation date and the page-2 procedure are actually present.
- Explain every new import, constructor, method, property, parameter, and output.
- No embedding, database insertion, RAG, API or downloader code in milestone 1.
  A future milestone introduces each of those after this checkpoint.
