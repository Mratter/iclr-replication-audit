"""Verify audit records, write results/status.json, and show where screening resumes."""
import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from frame import AREAS, ROOT, rank

OUTCOMES = ("reproduced", "partially reproduced", "not reproduced", "could not run")
LEDGER = Path("E:/Flagships/_orchestrator/modal-ledger.csv")


def main():
    with (ROOT / "pool/frame.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    keys = {(r["year"], r["id"]) for r in rows}
    assert len(rows) == len(keys)
    review_file = ROOT / "pool/reviews.jsonl"
    reviews = {}
    for line in review_file.read_text(encoding="utf-8").splitlines() if review_file.exists() else ():
        r = json.loads(line)
        key = str(r["year"]), r["id"]
        assert key in keys and key not in reviews and r["status"] in {"excluded", "pending", "eligible"}, key
        assert r["reason"] and r["sources"] and all(u.startswith("https://") for u in r["sources"]), key
        if r["status"] == "eligible":
            assert all(r.get(k) for k in ("claim", "target", "revision", "data", "compute")), key
        reviews[key] = r

    status = {}
    draw = []
    seen = set()
    for area in AREAS:
        queue = sorted((r for r in rows if r["area"] == area and not r["frame_reason"]), key=lambda r: rank("screen", r))
        counts = Counter()
        eligible = []
        next_row = None
        for pos, row in enumerate(queue):
            key = row["year"], row["id"]
            if key in reviews:
                assert counts["eligible"] < 8 and counts["unscreened"] == 0, key
                seen.add(key)
                decision = reviews[key]["status"]
                if decision == "eligible":
                    eligible.append(row)
            else:
                decision = "unscreened"
            counts[decision] += 1
            if next_row is None and decision in {"pending", "unscreened"}:
                next_row = (pos + 1, row["id"])
        closed = not counts["pending"] and (len(eligible) == 8 or not counts["unscreened"])
        status[area] = dict(queue=len(queue), **counts, closed=closed)
        if not closed:
            print(area, "next unresolved rank and forum:", next_row)
        for pos, row in enumerate(sorted(eligible, key=lambda r: rank("draw", r)), 1):
            draw.append(dict(rank=pos, area=area, year=row["year"], id=row["id"], role="attempt" if pos <= 6 else "reserve"))
    assert seen == reviews.keys()
    complete = all(s["closed"] for s in status.values())
    draw_path = ROOT / "pool/draw.csv"
    if complete:
        with draw_path.open("w", newline="", encoding="utf-8") as stream:
            fields = ["rank", "area", "year", "id", "role"]
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(sorted(draw, key=lambda r: (r["rank"], list(AREAS).index(r["area"]))))
    else:
        assert not draw_path.exists(), "draw exists while the pool is open"

    outcomes = dict.fromkeys(OUTCOMES, 0)
    for file in sorted((ROOT / "results").glob("*/outcome.json")):
        attempt = json.loads(file.read_text(encoding="utf-8"))
        assert complete and any(r["id"] == file.parent.name and r["role"] == "attempt" for r in draw)
        assert any(file.parent.glob("*.log")), file
        outcomes[attempt["outcome"]] += 1
    with LEDGER.open(encoding="utf-8-sig", newline="") as stream:
        ledger = [r for r in csv.DictReader(stream) if r["project"].strip().casefold() == "audit"]
    assert all(r["status"] in {"reserved", "actual"} for r in ledger), "review ledger status vocabulary"
    actual = sum((Decimal(r["usd_estimate"]) for r in ledger if r["status"] == "actual"), Decimal(0))
    summary = dict(program_rows=len(rows), frame_exclusions=dict(Counter(r["frame_reason"] for r in rows if r["frame_reason"])),
                   screening=status, draw_ready=complete, outcomes=outcomes, modal_ledger_rows=len(ledger),
                   modal_actual_usd=str(actual))
    out = ROOT / "results/status.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
