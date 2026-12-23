# Learning log

Initial status: scaffold and synthetic fixture prepared. No pipeline implementation
or local database integration has been performed.

| Milestone | Verified output | Concepts and methods I can explain | Next step |
| --- | --- | --- | --- |
| Scaffold | Git-ready placeholders, fixture and test answer key | Repository boundaries, local-data separation | Parse the sample PDF with Docling |

For each later milestone, record:
- File(s) changed and exact command run.
- Actual result or error, including the library versions used.
- What each new class/method does, its inputs and outputs, and why chosen.
- Alternative methods and when to use them.
- Tests or manual checks and measured results.
- What remains unimplemented.


## Phase 3: chunk embeddings (2026-12-22)
Added src/document_intelligence/document_processing/embeddings/embed_chunks.py and tests/integration/test_embeddings.py.
PyCharm ran embed_chunks.py with the project Python 3.13 interpreter and default input/output paths.
Result: 9 vectors saved; shape (9, 384); token check passed (maximum 133 of 256); L2 normalization passed; exit code 0.
Input: data/chunks/sample_insurance_notice_chunks.json. Output: data/embeddings/sample_insurance_notice_embeddings.json; original chunks are preserved.
Method: sentence-transformers/all-MiniLM-L6-v2 encodes contextualized text locally in batches, normalizes vectors, validates values and norms, and atomically writes metadata-rich JSON.
Alternative: hosted or larger embedding models may trade privacy, cost, latency, and quality differently; changing models requires re-embedding and evaluation.
Remaining: retrieval/index integration and evaluation are not verified here. Library versions were not captured in this run.
Test: PyCharm unittest run of tests/integration/test_embeddings.py passed (1 test, 33.9 seconds). It checks preservation, vector dimensions, finite values, norms, and metadata.
Git status at the project root reported no Git repository, so no branch merge was performed.
