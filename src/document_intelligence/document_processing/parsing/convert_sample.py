from pathlib import Path
from docling.document_converter import DocumentConverter

source=Path("tests/fixtures/sample_insurance_notice.pdf")

converter=DocumentConverter()

result=converter.convert(source)

document=result.document

print("Result Type:",type(result).__name__)
print("Status:",result.status)
print("Document Type:",type(document).__name__)
print("Pages:",document.num_pages())
print("Tables:",len(document.tables))

markdown=document.export_to_markdown()

Path("data/processed/sample_insurance_notice.md").write_text(
    markdown,encoding="utf-8"
)

structured_data=document.export_to_dict()
print("Structured data type:", type(structured_data).__name__)
print("JSON keys:", list(structured_data.keys()))

document.save_as_json("data/processed/sample_insurance_notice.json")

print("Page Numbers:",document.pages.keys())
table=document.tables[0]

print("Table Type:",type(table).__name__)
print("Table provenance:",table.prov)