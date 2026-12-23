import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "src" / "document_intelligence" / "document_processing" / "embeddings" / "embed_chunks.py"
INPUT = ROOT / "data" / "chunks" / "sample_insurance_notice_chunks.json"

class TestEmbeddings(unittest.TestCase):
    def test_produces_normalized_vectors_with_metadata(self):
        original = INPUT.read_bytes()
        chunks = json.loads(original)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "embeddings.json"
            result = subprocess.run([sys.executable, str(SCRIPT), "--input", str(INPUT), "--output", str(output)], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            records = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(INPUT.read_bytes(), original)
        self.assertEqual(len(records), len(chunks))
        for chunk, record in zip(chunks, records, strict=True):
            embedding = record.pop("embedding")
            meta = record.pop("embedding_metadata")
            self.assertEqual(record, chunk)
            self.assertEqual(len(embedding), 384)
            self.assertTrue(all(math.isfinite(value) for value in embedding))
            self.assertAlmostEqual(math.sqrt(sum(value * value for value in embedding)), 1.0, places=5)
            self.assertEqual(meta["dimension"], 384)
            self.assertTrue(meta["normalized"])
            self.assertEqual(meta["model"], "sentence-transformers/all-MiniLM-L6-v2")
