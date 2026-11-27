"""Apply documented, pre-execution replacements to the immutable seeded draw."""
import csv
import json
from pathlib import Path


def active_draw(root):
    with (root / "pool/draw.csv").open(newline="") as f:
        draw = list(csv.DictReader(f))
    selected = [dict(r) for r in draw if r["role"] == "attempt"]
    path = root / "pool/replacements.jsonl"
    if not path.exists():
        return selected
    used = set()
    for line in path.read_text().splitlines():
        item = json.loads(line)
        row = next(r for r in selected if r["id"] == item["original"])
        first = next(r for r in draw if r["role"] == "reserve" and r["area"] == row["area"] and r["id"] not in used)
        assert first["id"] == item["replacement"] and item["evidence"] and item["reason"]
        old = root / "results" / row["id"]
        assert not old.exists() or not any(old.glob(row["id"]+"-*.json")), "replacement after execution"
        used.add(first["id"])
        row.update(id=first["id"], year=first["year"])
    return selected
