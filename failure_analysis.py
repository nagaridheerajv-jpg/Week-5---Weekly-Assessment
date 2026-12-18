import ast
import re
from pathlib import Path
from typing import Any

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = PROJECT_DIR / "evaluation_results"
DEFAULT_INPUT = RESULTS_DIR / "with_reranker_ragas.csv"
METRICS = (
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
)
REQUIRED_COLUMNS = {
    "question",
    "answer",
    "contexts",
    "ground_truth",
    *METRICS,
}


def parse_contexts(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if value is None or pd.isna(value):
        return []

    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError, TypeError):
        return [str(value)]

    return parsed if isinstance(parsed, list) else [str(parsed)]


def normalize(text: Any) -> set[str]:
    return set(re.findall(r"\w+", str(text).lower()))


def _is_abstention(text: Any) -> bool:
    normalized = re.sub(r"[^a-z]", "", str(text).casefold())
    return normalized in {"idontknow", "idonotknow"}


def classify_failure(row: pd.Series) -> str:
    answer = str(row["answer"])
    ground_truth = str(row["ground_truth"])
    contexts = parse_contexts(row["contexts"])

    if _is_abstention(ground_truth):
        if _is_abstention(answer):
            return "No failure - correct abstention"
        return "Generation / Abstention failure"

    expected_words = normalize(ground_truth)
    if not expected_words:
        return "Insufficient ground truth for classification"

    context_words = normalize(" ".join(str(context) for context in contexts))
    overlap = len(expected_words & context_words) / len(expected_words)

    if overlap < 0.30:
        return "Possible Retrieval Failure"

    return "Possible Generation Failure"


def analyze_failures(
    input_path: str | Path = DEFAULT_INPUT,
    output_path: str | Path | None = None,
) -> pd.DataFrame:
    source_path = Path(input_path)
    if not source_path.is_file():
        raise FileNotFoundError(
            f"Evaluation results not found: {source_path}. "
            "Run evaluate_two_configs.py first or pass a valid CSV path."
        )

    df = pd.read_csv(source_path)
    missing_columns = REQUIRED_COLUMNS.difference(df.columns)
    if missing_columns:
        raise ValueError(
            f"Evaluation CSV is missing required columns: "
            f"{', '.join(sorted(missing_columns))}"
        )
    if df.empty:
        raise ValueError(f"Evaluation CSV contains no rows: {source_path}")

    for column in ("question", "answer", "ground_truth"):
        if df[column].isna().any():
            raise ValueError(f"Evaluation CSV contains empty values in '{column}'")

    for metric in METRICS:
        df[metric] = pd.to_numeric(df[metric], errors="coerce")

    df[list(METRICS)] = df[list(METRICS)].replace(
        [float("inf"), float("-inf")],
        float("nan"),
    )
    df["average_score"] = df[list(METRICS)].mean(axis=1)

    scored_questions = df.dropna(subset=["average_score"])
    if scored_questions.empty:
        raise ValueError(
            f"No numeric RAGAS scores found in evaluation CSV: {source_path}"
        )

    worst_questions = scored_questions.nsmallest(3, "average_score").copy()
    worst_questions["failure_classification"] = worst_questions.apply(
        classify_failure,
        axis=1,
    )

    print("\n========== THREE WORST QUESTIONS ==========")
    for index, (_, row) in enumerate(worst_questions.iterrows(), start=1):
        print(f"\n--- Worst Question {index} ---")
        print("Question:", row["question"])
        print("Expected:", row["ground_truth"])
        print("Generated:", row["answer"])
        print("Average Score:", round(row["average_score"], 4))

        for metric in METRICS:
            print(f"{metric}: {row[metric]}")

        print("Contexts:")
        for context in parse_contexts(row["contexts"]):
            print("-", context)
        print("Initial Classification:", row["failure_classification"])

    destination = (
        Path(output_path)
        if output_path is not None
        else source_path.parent / "three_worst_questions.csv"
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    worst_questions.to_csv(destination, index=False)
    print(f"\nSaved: {destination}")
    return worst_questions


if __name__ == "__main__":
    analyze_failures()
