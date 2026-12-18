
from hybrid_search import (
    bm25_search,
    vector_search,
    hybrid_rrf_search,
    hybrid_search
)

# Evaluation questions and matching evidence from the indexed documents.
test_cases = [
    {
        "question": "Who is employee NT1004?",
        "expected_contains": "NT1004 | Ananya Menon"
    },
    {
        "question": "What is NT1021's job role?",
        "expected_contains": "NT1021 | Manoj Iyer"
    },
    {
        "question": "How many earned leave days are granted per year?",
        "expected_contains": "Earned Leave (EL) 18 days per year"
    },
    {
        "question": "How many sick leave days are granted per year?",
        "expected_contains": "Sick Leave (SL) 12 days per year"
    },
    {
        "question": "How do employees apply for leave?",
        "expected_contains": "Leave must be applied for in the HRMS portal"
    },
    {
        "question": "Which days are employees allowed to work from home?",
        "expected_contains": "Monday and Friday are work-from-home days"
    },
    {
        "question": "How long is the probation period for new employees?",
        "expected_contains": "probation period of 6 months"
    },
    {
        "question": "When is salary credited each month?",
        "expected_contains": "Salary is credited on the last working day of each month"
    },
    {
        "question": "How much family health insurance coverage is provided?",
        "expected_contains": "INR 5,00,000"
    },
    {
        "question": "How many weeks of maternity leave are available?",
        "expected_contains": "Maternity Leave 26 weeks"
    }
]


# Check whether the correct chunk is in top 3
def is_hit(results, expected_contains):

    expected = expected_contains.lower()

    for result in results[:3]:
        text = result["text"].lower()

        if expected in text:
            return True

    return False


# Store hit counts
methods = {
    "BM25": 0,
    "Vector": 0,
    "Hybrid RRF": 0,
    "Hybrid + Reranker": 0
}


# Evaluate all 10 questions
for number, test in enumerate(test_cases, start=1):

    query = test["question"]
    expected = test["expected_contains"]

    print("\n" + "=" * 60)
    print(f"QUESTION {number}: {query}")

    # 1. BM25
    bm25_results = bm25_search(query, k=3)

    # 2. Vector Search
    vector_results = vector_search(query, k=3)

    # 3. Hybrid RRF
    hybrid_results = hybrid_rrf_search(
        query,
        retrieve_k=20,
        final_k=3
    )

    # 4. Hybrid + Cross-Encoder
    reranked_results = hybrid_search(
        query,
        retrieve_k=20,
        final_k=3
    )

    # Check hits
    results_to_check = {
        "BM25": bm25_results,
        "Vector": vector_results,
        "Hybrid RRF": hybrid_results,
        "Hybrid + Reranker": reranked_results
    }

    for method, results in results_to_check.items():

        hit = is_hit(results, expected)

        if hit:
            methods[method] += 1

        print(
            f"{method}: {'HIT' if hit else 'MISS'}"
        )


# Final comparison
print("\n\n========== FINAL HIT RATE @ 3 ==========")

total_questions = len(test_cases)

for method, hits in methods.items():

    hit_rate = (hits / total_questions) * 100

    print(
        f"{method}: {hits}/{total_questions} "
        f"= {hit_rate:.2f}%"
    )
