
from router import route_question


test_questions = [

    # 1. Policy -> RAG
    "What is the work from home policy?",

    # 2. Policy -> RAG
    "What are the company security practices and guidelines?",

    # 3. Data -> SQL
    "What is the leave balance of EMP-1001?",

    # 4. Data -> SQL
    "How many employees are working in IT department?",

    # 5. Mixed -> Both
    "What is the leave policy and what is the remaining leaves of EMP-1001?",

    # 6. Mixed -> Both
    "Explain the IT security policy and how many employees are in IT?"
]


for number, question in enumerate(test_questions, start=1):

    print("\n" + "=" * 60)
    print(f"QUESTION {number}: {question}")

    result = route_question(question)

    print("ROUTE CHOSEN:", result["route"].upper())

    if result["rag_results"]:
        print("\nRAG RESULTS:")
        for item in result["rag_results"]:
            print("Source:", item["source"])
            print("Text:", item["text"][:200])

    if result["sql_results"]:
        print("\nSQL RESULTS:")
        print(result["sql_results"])

    if result.get("message"):
        print("Message:", result["message"])
