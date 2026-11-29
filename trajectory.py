import json
from pathlib import Path


def save_trajectory(
    record: dict,
    file_path: str = "data/trajectories.jsonl",
):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )