import json
import unittest
from pathlib import Path
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import ConversionStatus



class TestConversion(unittest.TestCase):
    def test_sample_document(self):
        fixtures=Path("tests/fixtures")
        expected=json.loads(
            (fixtures / "expected_results.json").read_text(encoding="utf-8")
        )
        result=DocumentConverter().convert(
            fixtures/"sample_insurance_notice.pdf"
        )
        document=result.document
        self.assertEqual(result.status,ConversionStatus.SUCCESS)
        self.assertEqual(document.num_pages(),expected["expected_page_count"])
        page_one=document.export_to_markdown(page_no=1)
        page_two = document.export_to_markdown(page_no=2)
        self.assertIn(expected["extraction"]["policy_number"],page_one)
        for phrase in expected["retrieval_checks"][2]["must_contain"]:
            print(phrase)
            self.assertIn(phrase,page_two)
