import json

from pathlib import Path
from transformers import AutoTokenizer
from docling_core.types import DoclingDocument
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from docling.chunking import HybridChunker


PROJECT_ROOT = Path(__file__).resolve().parents[4]

JSON_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "sample_insurance_notice.json"
)

document = DoclingDocument.load_from_json(JSON_PATH)

model = "sentence-transformers/all-MiniLM-L6-v2"

hf_tokenizer = AutoTokenizer.from_pretrained(model)

tokenizer = HuggingFaceTokenizer(
    tokenizer=hf_tokenizer,
    max_tokens=240
)

chunker = HybridChunker(
    tokenizer=tokenizer,
    merge_peers=True
)

chunks = list(chunker.chunk(dl_doc=document))

chunk_records = []

for index, chunk in enumerate(chunks):

    contextualized_text = chunker.contextualize(chunk)

    token_ids = hf_tokenizer.encode(
        contextualized_text,
        add_special_tokens=True,
        truncation=False
    )

    if len(token_ids) > 256:
        raise ValueError(
            f"Chunk {index} exceeds the model token limit"
        )

    page_numbers = set()
    content_types = set()
    document_references = []
    bounding_boxes = []

    for item in chunk.meta.doc_items:

        content_types.add(item.label.value)

        document_references.append(item.self_ref)

        for provenance in item.prov:

            page_numbers.add(provenance.page_no)

            bounding_boxes.append({
                "document_reference": item.self_ref,
                "page_number": provenance.page_no,
                "bbox": provenance.bbox.model_dump(
                    mode="json"
                )
            })

    chunk_record = {
        "chunk_id": f"{JSON_PATH.stem}_{index}",
        "source_document": (
            chunk.meta.origin.filename
            if chunk.meta.origin else None
        ),
        "headings": chunk.meta.headings or [],
        "page_numbers": sorted(page_numbers),
        "content_types": sorted(content_types),
        "document_references": document_references,
        "bounding_boxes": bounding_boxes,
        "raw_text": chunk.text,
        "contextualized_text": contextualized_text,
        "token_count": len(token_ids)
    }

    chunk_records.append(chunk_record)

    print(f"Chunk {index}: {len(token_ids)} tokens")


OUTPUT_DIR = PROJECT_ROOT / "data" / "chunks"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / f"{JSON_PATH.stem}_chunks.json"

OUTPUT_PATH.write_text(
    json.dumps(
        chunk_records,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print(f"Total chunks saved: {len(chunk_records)}")
print(f"Chunks saved to: {OUTPUT_PATH}")