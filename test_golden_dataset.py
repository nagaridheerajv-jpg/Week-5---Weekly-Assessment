import json
from pathlib import Path

file_path = Path(__file__).resolve().parent / "database" / "golden_dataset.jsonl"

dataset = []

with file_path.open("r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            dataset.append(json.loads(line))

print("Total questions:", len(dataset))

answerable = [
    item for item in dataset
    if item.get("answerable", True)
]

unanswerable = [
    item for item in dataset
    if item.get("answerable") is False
]

print("Answerable questions:", len(answerable))
print("Unanswerable questions:", len(unanswerable))

assert len(dataset) == 15
assert len(unanswerable) == 3
assert len({item["id"] for item in dataset}) == len(dataset)

for item in dataset:
    assert item.get("question", "").strip()
    expected_answer = item.get("expected_answer", "").strip()
    assert expected_answer
    assert not expected_answer.startswith("[Enter ")
    assert isinstance(item.get("answerable"), bool)

    if item["answerable"]:
        assert item.get("source_document")
        assert item.get("source_location")
    else:
        assert expected_answer == "I don't know"
        assert item.get("source_document") is None
        assert item.get("source_location") is None

print("Golden dataset validation successful!")
