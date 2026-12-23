import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[4]

CHUNKS_PATH = (
    PROJECT_ROOT
    / "data"
    / "chunks"
    / "sample_insurance_notice_chunks.json"
)

chunks = json.loads(
    CHUNKS_PATH.read_text(encoding="utf-8")
)

assert len(chunks) == 9, "Unexpected chunk count"

chunk_ids = set()

for chunk in chunks:

    assert chunk["chunk_id"] not in chunk_ids, (
        "Duplicate chunk ID"
    )

    chunk_ids.add(chunk["chunk_id"])

    assert chunk["contextualized_text"].strip(), (
        "Empty contextualized text"
    )

    assert 0 < chunk["token_count"] <= 256, (
        "Invalid token count"
    )

    assert chunk["page_numbers"], (
        "Missing page numbers"
    )

    assert chunk["source_document"], (
        "Missing source document"
    )

    assert chunk["document_references"], (
        "Missing document references"
    )

    print(f'{chunk["chunk_id"]}: PASSED')


assert any(
    "table" in chunk["content_types"]
    and "001-728194-A" in chunk["raw_text"]
    for chunk in chunks
), "Expected policy table not found"


print("\nAll chunk validation checks passed!")