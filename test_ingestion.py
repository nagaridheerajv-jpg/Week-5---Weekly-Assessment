
from ingestion import ingest_documents

paths = [
    "documents/hr_policy.pdf",
    "documents/employee_handbook.docx",
    "documents/company_data.xlsx"
]

result = ingest_documents(paths)

print("\nINGESTION RESULT:")
print(result)
