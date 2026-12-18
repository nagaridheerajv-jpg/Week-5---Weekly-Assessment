
from hybrid_search import hybrid_search

query = "What is the HR salary policy?"

# Test 1: Employee role
print("\n===== EMPLOYEE ROLE =====")

employee_results = hybrid_search(
    query,
    retrieve_k=20,
    final_k=5,
    role="Employee"
)

for result in employee_results:
    print("Source:", result["source"])
    print("Allowed roles:", result["allowed_roles"])

# Employees may retrieve only documents explicitly available to their role.
for result in employee_results:
    assert "Employee" in result["allowed_roles"]
    assert not result["source"].endswith("company_data.xlsx")

print("PASS: Employee cannot retrieve HR-only company data")


# Test 2: HR role
print("\n===== HR ROLE =====")

hr_results = hybrid_search(
    query,
    retrieve_k=20,
    final_k=5,
    role="HR"
)

for result in hr_results:
    print("Source:", result["source"])
    print("Allowed roles:", result["allowed_roles"])
    assert "HR" in result["allowed_roles"]

assert any(result["source"].endswith("company_data.xlsx") for result in hr_results)
print("PASS: HR can retrieve HR-only company data")
