import argparse
import json
import os
import tempfile
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[4]

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EXPECTED_DIMENSION = 384
MAX_TOKENS = 256
BATCH_SIZE = 32
NORM_TOLERANCE = 1e-5

DEFAULT_INPUT = (
    PROJECT_ROOT
    / "data"
    / "chunks"
    / "sample_insurance_notice_chunks.json"
)

DEFAULT_OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "embeddings"
    / "sample_insurance_notice_embeddings.json"
)


def load_chunks(input_path: Path) -> list[dict]:
    """Load and validate the original chunk records."""

    with input_path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list) or not records:
        raise ValueError("Input must contain a non-empty list of chunks.")

    seen_ids = set()

    for index, record in enumerate(records, start=1):

        if not isinstance(record, dict):
            raise ValueError(f"Record {index} must be a dictionary.")

        chunk_id = record.get("chunk_id")

        if not isinstance(chunk_id, str) or not chunk_id.strip():
            raise ValueError(f"Record {index} has an empty or invalid chunk ID.")

        normalized_id = chunk_id.strip()

        if normalized_id in seen_ids:
            raise ValueError(f"Duplicate chunk ID: {chunk_id}")

        seen_ids.add(normalized_id)

        text = record.get("contextualized_text")

        if not isinstance(text, str) or not text.strip():
            raise ValueError(
                f"Chunk {chunk_id} has empty or invalid contextualized text."
            )

        # Prevent accidentally overwriting existing record fields.
        if "embedding" in record or "embedding_metadata" in record:
            raise ValueError(
                f"Chunk {chunk_id} already contains embedding fields."
            )

    return records


def validate_token_lengths(
    model: SentenceTransformer,
    records: list[dict]
) -> tuple[list[int], int]:
    """Check token lengths without silently truncating text."""

    tokenizer = model.tokenizer
    model_limit = model.max_seq_length

    if not isinstance(model_limit, int) or model_limit <= 0:
        raise ValueError("Unable to determine the model's sequence limit.")

    effective_limit = min(MAX_TOKENS, model_limit)

    token_counts = []

    for record in records:

        chunk_id = record["chunk_id"]
        text = record["contextualized_text"]

        token_ids = tokenizer.encode(
            text,
            add_special_tokens=True,
            truncation=False
        )

        token_count = len(token_ids)

        if token_count > effective_limit:
            raise ValueError(
                f"Chunk {chunk_id} contains {token_count} tokens. "
                f"Maximum allowed: {effective_limit}. "
                "Embedding generation stopped to prevent truncation."
            )

        token_counts.append(token_count)

    return token_counts, effective_limit


def generate_embeddings(
    model: SentenceTransformer,
    records: list[dict]
) -> np.ndarray:
    """Generate normalized embeddings for all contextualized texts."""

    texts = [
        record["contextualized_text"]
        for record in records
    ]

    embeddings = model.encode(
        texts,
        prompt="",
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    return np.asarray(embeddings)


def validate_embeddings(
    embeddings: np.ndarray,
    expected_count: int
) -> np.ndarray:
    """Validate vector count, dimensions, finite values and L2 norms."""

    expected_shape = (
        expected_count,
        EXPECTED_DIMENSION
    )

    if embeddings.shape != expected_shape:
        raise ValueError(
            f"Invalid embedding shape: {embeddings.shape}. "
            f"Expected: {expected_shape}."
        )

    if not np.isfinite(embeddings).all():
        raise ValueError(
            "Embeddings contain NaN or infinite values."
        )

    norms = np.linalg.norm(
        embeddings.astype(np.float64),
        axis=1
    )

    if np.any(norms == 0):
        raise ValueError("One or more embeddings have zero norm.")

    if not np.allclose(
        norms,
        1.0,
        atol=NORM_TOLERANCE,
        rtol=0.0
    ):
        raise ValueError(
            "One or more embeddings are not unit-normalized."
        )

    return norms


def save_json_atomically(
    records: list[dict],
    output_path: Path
) -> None:
    """Write complete JSON to a temporary file before replacing output."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=output_path.parent,
            prefix=f".{output_path.stem}_",
            suffix=".tmp",
            delete=False
        ) as temporary_file:

            temporary_path = Path(temporary_file.name)

            json.dump(
                records,
                temporary_file,
                indent=4,
                ensure_ascii=False,
                allow_nan=False
            )

            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.replace(temporary_path, output_path)

    finally:

        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main() -> None:

    parser = argparse.ArgumentParser(
        description="Generate validated embeddings for document chunks."
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT
    )

    args = parser.parse_args()

    input_path = args.input.resolve()
    output_path = args.output.resolve()

    if input_path == output_path:
        raise ValueError(
            "Input and output paths must be different."
        )

    print("Input:", input_path)
    print("Output:", output_path)

    # Step 1: Load and validate chunk records.
    records = load_chunks(input_path)

    print("Total chunks:", len(records))

    # Step 2: Load the pretrained model exactly once.
    print("Loading model:", MODEL_NAME)

    model = SentenceTransformer(MODEL_NAME)

    # Step 3: Check token lengths before embedding generation.
    token_counts, effective_limit = validate_token_lengths(
        model,
        records
    )

    print("Maximum allowed tokens:", effective_limit)
    print("Maximum actual chunk tokens:", max(token_counts))
    print("Token validation: PASSED")

    # Step 4: Generate all embeddings in batches.
    embeddings = generate_embeddings(
        model,
        records
    )

    # Step 5: Validate the generated vectors.
    norms = validate_embeddings(
        embeddings,
        expected_count=len(records)
    )

    print("Embedding shape:", embeddings.shape)
    print("Minimum L2 norm:", float(norms.min()))
    print("Maximum L2 norm:", float(norms.max()))
    print("Embedding validation: PASSED")

    # Step 6: Preserve original records and append embedding data.
    output_records = []

    for record, vector, token_count, norm in zip(
        records,
        embeddings,
        token_counts,
        norms,
        strict=True
    ):

        output_record = {
            **record,

            "embedding": vector.tolist(),

            "embedding_metadata": {
                "model": MODEL_NAME,
                "dimension": EXPECTED_DIMENSION,
                "normalized": True,
                "token_count": token_count,
                "max_tokens": effective_limit,
                "l2_norm": float(norm)
            }
        }

        output_records.append(output_record)

    # Step 7: Save only after every validation has passed.
    save_json_atomically(
        output_records,
        output_path
    )

    print("\nEmbedding generation completed successfully.")
    print("Total embeddings saved:", len(output_records))
    print("Saved to:", output_path)
    print("Original chunk file remains unchanged.")


if __name__ == "__main__":
    main()