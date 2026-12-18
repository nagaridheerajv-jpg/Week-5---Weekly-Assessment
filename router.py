
import re
from hybrid_search import hybrid_search
from loaders.sql_tools import get_leave_balance, count_employees


# Identify question type
def classify_question(question):

    q = question.lower()

    policy_keywords = [
        "policy", "rule", "guideline",
        "procedure", "eligible", "allowed",
        "work from home", "leave policy",
        "security practices"
    ]

    data_keywords = [
        "leave balance", "remaining leaves",
        "employee count", "how many employees",
        "number of employees", "emp-"
    ]

    has_policy = any(word in q for word in policy_keywords)
    has_data = any(word in q for word in data_keywords)

    # Mixed question
    if has_policy and has_data:
        return "both"

    # Policy question
    if has_policy:
        return "rag"

    # Data question
    if has_data:
        return "sql"

    return "unknown"


# Extract department from question
def extract_department(question):

    departments = [
        "HR", "IT", "Finance", "Marketing"
    ]

    for department in departments:
        pattern = (
            r"\b" + re.escape(department) +
            r"\b"
        )

        if re.search(pattern, question, re.IGNORECASE):
            return department

    return None


# Execute SQL tools based on question
def execute_sql_tool(question):

    q = question.lower()
    results = {}

    # Employee leave balance
    emp_match = re.search(
        r"\bEMP-\d+\b",
        question,
        re.IGNORECASE
    )

    if "leave balance" in q or "remaining leaves" in q:

        if emp_match:
            emp_id = emp_match.group(0).upper()
            results["leave_balance"] = get_leave_balance(emp_id)
        else:
            results["leave_balance"] = {
                "message": "Employee ID not found in question"
            }

    # Employee count
    elif (
        "employee count" in q
        or "how many employees" in q
        or "number of employees" in q
    ):

        department = extract_department(question)

        if department:
            results["employee_count"] = count_employees(department)
        else:
            results["employee_count"] = {
                "message": "Department not found in question"
            }

    return results


# Main question router
def route_question(question,role="Employee"):

    route = classify_question(question)

    response = {
        "question": question,
        "route": route,
        "rag_results": [],
        "sql_results": {}
    }

    # Policy -> RAG
    if route == "rag":

        response["rag_results"] = hybrid_search(
            question,
            retrieve_k=20,
            final_k=5,
             role=role
        )

    # Data -> SQL
    elif route == "sql":

        response["sql_results"] = execute_sql_tool(question)

    # Mixed -> Both
    elif route == "both":

        response["rag_results"] = hybrid_search(
            question,
            retrieve_k=20,
            final_k=5
        )

        response["sql_results"] = execute_sql_tool(question)

    else:
        response["message"] = (
            "Could not identify question type. "
            "Please ask about a company policy or employee data."
        )

    return response
