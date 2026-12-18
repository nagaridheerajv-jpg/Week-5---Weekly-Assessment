
import os
import json
from pathlib import Path

import pandas as pd

from dotenv import load_dotenv
from datasets import Dataset

from langchain_openai import ChatOpenAI
from openai import OpenAI

from ragas import evaluate
from ragas.embeddings.base import embedding_factory
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)

from hybrid_search import hybrid_rrf_search, hybrid_search


# ------------------------------------------------
# 1. Load API key
# ------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / ".env")

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY missing in .env file")


# ------------------------------------------------
# 2. Configure answer LLM and RAGAS judge
# ------------------------------------------------

answer_llm = ChatOpenAI(
    model=os.getenv("RAG_ANSWER_MODEL", "gpt-4o-mini"),
    temperature=0
)

judge_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
judge_llm = llm_factory(
    os.getenv("RAG_JUDGE_MODEL", "gpt-4o-mini"),
    client=judge_client,
)
judge_embeddings = embedding_factory(
    "openai",
    model="text-embedding-3-small",
    client=judge_client,
)
ragas_metrics = [
    Faithfulness(llm=judge_llm),
    AnswerRelevancy(llm=judge_llm, embeddings=judge_embeddings),
    ContextPrecision(llm=judge_llm),
    ContextRecall(llm=judge_llm),
]


# ------------------------------------------------
# 3. Load golden dataset
# ------------------------------------------------

GOLDEN_FILE = PROJECT_DIR / "database" / "golden_dataset.jsonl"

golden_questions = []

with GOLDEN_FILE.open("r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            golden_questions.append(json.loads(line))

print("Golden questions loaded:", len(golden_questions))


# ------------------------------------------------
# 4. Generate answer using retrieved contexts
# ------------------------------------------------

def generate_answer(question, contexts):

    if not contexts:
        return "I don't know"

    context_text = "\n\n".join(contexts)

    prompt = f"""
You are an enterprise document assistant.

Answer the question only using the supplied context.

If the answer is not available in the context,
respond exactly: I don't know.

Context:
{context_text}

Question:
{question}

Answer:
"""

    response = answer_llm.invoke(prompt)

    return response.content.strip()


# ------------------------------------------------
# 5. Run one configuration
# ------------------------------------------------

def run_configuration(config_name, use_reranker):

    print("\n====================================")
    print("Running:", config_name)
    print("====================================")

    evaluation_rows = []

    for item in golden_questions:

        question = item["question"]
        ground_truth = item["expected_answer"]

        print("\nQuestion:", question)

        # Configuration A: without reranker
        if use_reranker is False:

            results = hybrid_rrf_search(
                question,
                retrieve_k=20,
                final_k=5,
                role="Employee"
            )

        # Configuration B: with reranker
        else:

            results = hybrid_search(
                question,
                retrieve_k=20,
                final_k=5,
                role="Employee"
            )

        # Extract retrieved text
        contexts = [
            result["text"]
            for result in results
        ]

        # Generate answer
        answer = generate_answer(question, contexts)

        print("Retrieved chunks:", len(contexts))
        print("Generated answer:", answer)

        evaluation_rows.append({
            "question": question,
            "answer": answer,
            "contexts": contexts,
            "ground_truth": ground_truth
        })

    # Save raw answers and contexts
    output_dir = PROJECT_DIR / "evaluation_results"
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / f"{config_name}_answers.json"

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(
            evaluation_rows,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Convert rows into RAGAS dataset
    dataset = Dataset.from_list(evaluation_rows)

    # Run four RAGAS metrics
    result = evaluate(
        dataset=dataset,
        metrics=ragas_metrics,
    )

    # Convert results into DataFrame
    result_df = result.to_pandas()

    csv_path = output_dir / f"{config_name}_ragas.csv"

    result_df.to_csv(csv_path, index=False)

    print("\nIndividual RAGAS results:")
    print(result_df)

    # Calculate average scores
    metric_names = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall"
    ]

    average_scores = {}

    for metric in metric_names:
        average_scores[metric] = float(
            pd.to_numeric(
                result_df[metric],
                errors="coerce"
            ).mean()
        )

    print("\nAverage scores:")
    for metric, score in average_scores.items():
        print(f"{metric}: {score:.4f}")

    return average_scores


# ------------------------------------------------
# 6. Run both configurations
# ------------------------------------------------

config_a = run_configuration(
    config_name="without_reranker",
    use_reranker=False
)

config_b = run_configuration(
    config_name="with_reranker",
    use_reranker=True
)


# ------------------------------------------------
# 7. Compare both configurations
# ------------------------------------------------

comparison = pd.DataFrame([
    {
        "configuration": "Without Reranker",
        **config_a
    },
    {
        "configuration": "With Reranker",
        **config_b
    }
])

print("\n====================================")
print("FINAL CONFIGURATION COMPARISON")
print("====================================")

print(comparison.to_string(index=False))

comparison.to_csv(
    PROJECT_DIR / "evaluation_results" / "configuration_comparison.csv",
    index=False
)

print("\nEvaluation completed successfully!")
print("Results saved in evaluation_results folder.")
