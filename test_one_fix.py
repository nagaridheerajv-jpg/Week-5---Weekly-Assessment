
from hybrid_search import hybrid_search
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

answer_llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

def generate_answer(question, contexts):
    if not contexts:
        return "I don't know"

    context_text = "\n\n".join(contexts)

    prompt = f"""
Answer only using the context.
Do not invent information.
If the answer is unavailable, say I don't know.

Context:
{context_text}

Question:
{question}

Answer:
"""

    return answer_llm.invoke(prompt).content.strip()

# Replace with one actual generation-failure question
question = "What is the company's work from home policy?"

results = hybrid_search(
    question,
    retrieve_k=20,
    final_k=5,
    role="Employee"
)

contexts = [item["text"] for item in results]

answer = generate_answer(question, contexts)

print("Question:", question)
print("\nRetrieved contexts:")
for context in contexts:
    print("-", context)

print("\nNew answer:", answer)