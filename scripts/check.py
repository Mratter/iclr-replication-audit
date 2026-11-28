"""Verify audit records, write results/status.json, and show where screening resumes."""
import csv
import io
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from frame import AREAS, ROOT, rank
from selection import active_draw

OUTCOMES = ("reproduced", "partially reproduced", "not reproduced", "could not run")
LEDGER = Path("E:/Flagships/_orchestrator/modal-ledger.csv")
MODAL_CAP = Decimal("10")  # raised from 5 on 28 November 2026; see AGENTS.md


def costs(ledger):
    actual = Decimal(0)
    pending = {}
    billed = {}
    bounds = {}
    for row in ledger:
        amount = Decimal(row["usd_estimate"])
        assert amount.is_finite() and amount >= 0, row["purpose"]
        purpose = row["purpose"].strip()
        assert purpose
        if row["status"] == "reserved":
            assert purpose not in pending and amount <= 1, purpose
            assert purpose not in bounds, purpose
            bounds[purpose] = pending[purpose] = amount
        elif row["status"] == "reconciled":
            assert purpose in billed and amount <= bounds[purpose], purpose
            actual += amount - billed[purpose]
            billed[purpose] = amount
        else:
            assert row["status"] == "actual" and purpose in pending, purpose
            assert amount <= pending.pop(purpose), purpose
            billed[purpose] = amount
            actual += amount
        assert actual + sum(pending.values()) <= MODAL_CAP, "project cap exceeded"
    return actual, sum(pending.values(), Decimal(0))


def freeze(path, draw):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=["rank", "area", "year", "id", "role"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(draw)
    if path.exists():
        assert path.read_text(encoding="utf-8") == stream.getvalue(), f"frozen draw differs: {path.name}"
    else:
        with path.open("x", newline="", encoding="utf-8") as dest:
            dest.write(stream.getvalue())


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
        pending_before_cutoff = False
        for pos, row in enumerate(queue):
            key = row["year"], row["id"]
            if key in reviews:
                assert counts["unscreened"] == 0, key
                seen.add(key)
                decision = reviews[key]["status"]
                if len(eligible) < 8 and decision == "pending":
                    pending_before_cutoff = True
                if len(eligible) < 8 and decision == "eligible":
                    eligible.append(row)
            else:
                decision = "unscreened"
            counts[decision] += 1
            if next_row is None and decision in {"pending", "unscreened"}:
                next_row = (pos + 1, row["id"])
        closed = not pending_before_cutoff and (len(eligible) == 8 or not counts["unscreened"])
        status[area] = dict(queue=len(queue), **counts, closed=closed)
        if not closed:
            print(area, "next unresolved rank and forum:", next_row)
        for pos, row in enumerate(sorted(eligible, key=lambda r: rank("draw", r)), 1):
            draw.append(dict(rank=pos, area=area, year=row["year"], id=row["id"], role="attempt" if pos <= 6 else "reserve"))
    assert seen == reviews.keys()
    complete = all(s["closed"] for s in status.values())
    draw_path = ROOT / "pool/draw.csv"
    papers = {(r["year"], r["id"]): r["title"].strip().casefold() for r in rows}
    assert len({(r["year"], papers[r["year"], r["id"]]) for r in draw}) == len(draw), "duplicate paper in draw"
    for area in AREAS:
        path = ROOT / f"pool/draw-{area}.csv"
        if status[area]["closed"]:
            freeze(path, [r for r in draw if r["area"] == area])
        else:
            assert not path.exists(), f"frozen area reopened: {area}"
    if complete:
        freeze(draw_path, sorted(draw, key=lambda r: (r["rank"], list(AREAS).index(r["area"]))))
    else:
        assert not draw_path.exists(), "draw exists while the pool is open"

    attempted = active_draw(ROOT) if complete else draw
    outcomes = dict.fromkeys(OUTCOMES, 0)
    for file in sorted((ROOT / "results").glob("*/outcome.json")):
        attempt = json.loads(file.read_text(encoding="utf-8"))
        assert any(r["id"] == file.parent.name and r["role"] == "attempt" and status[r["area"]]["closed"] for r in attempted)
        assert any(file.parent.glob("*.log")), file
        outcomes[attempt["outcome"]] += 1
    with LEDGER.open(encoding="utf-8-sig", newline="") as stream:
        ledger = [r for r in csv.DictReader(stream) if r["project"].strip().casefold() == "audit"]
    actual, reserved = costs(ledger)
    review_counts = Counter(r["status"] for r in reviews.values())
    total_queue = sum(s["queue"] for s in status.values())
    summary = dict(program_rows=len(rows), frame_exclusions=dict(Counter(r["frame_reason"] for r in rows if r["frame_reason"])),
                   queue=total_queue, reviewed=len(reviews), review_decisions=dict(review_counts),
                   unscreened=total_queue-len(reviews), screening=status, draw_ready=complete,
                   outcomes=outcomes, modal_ledger_rows=len(ledger), modal_actual_usd=str(actual),
                   modal_outstanding_usd=str(reserved), modal_cap_usd=str(MODAL_CAP))
    out = ROOT / "results/status.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    trial = dict(purpose="example", status="reserved", usd_estimate="0.90")
    assert costs([trial]) == (0, Decimal("0.90"))
    assert costs([trial, dict(trial, status="actual", usd_estimate="0.35")]) == (Decimal("0.35"), 0)
    main()
