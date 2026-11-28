"""Rank deep-dive candidates by the 28 November PROTOCOL.md amendment and record feasibility decisions.

Usage: python -B scripts/select_deep_dives.py            print both rankings
       python -B scripts/select_deep_dives.py --write    also write results/meta/deep-dive-selection.json
Feasibility facts per candidate (seeds in the adjudicated run, whether it completed) live in
attempts/deep-dive-feasibility.json and are checked against the run journals here.
"""
import csv
import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from selection import active_draw  # noqa: E402

TIMING_CLAIMS = {"Bt1vnCnAVS"}
DATASETS = {"qetBM8nLkf": 34, "aJ3tiX1Tu4": 6, "Y1r9yCMzeA": 1, "9tKC0YM8sX": 1}
BUDGET = Decimal("1.75")


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def billed(ident, log):
    rows = read(ROOT / "results/billing.json")["rows"]
    purpose = log[:-4]
    job = read(ROOT / "results" / ident / (purpose + ".json"))
    return job, sum(Decimal(str(r["cost"])) for r in rows if r["object_id"] == job["app_id"])


def main(write):
    order = [r["id"] for r in active_draw(ROOT)]
    outcomes = {i: read(ROOT / "results" / i / "outcome.json") for i in order}
    with (ROOT / "results/meta/comparisons.csv").open(encoding="utf-8") as f:
        comps = list(csv.DictReader(f))
    disc = {}
    for c in comps:
        if c["paper"] in TIMING_CLAIMS or "seconds" in c["metric"] or c["absolute_discrepancy_over_tolerance"] == "":
            continue
        d = float(c["absolute_discrepancy_over_tolerance"])
        if d > disc.get(c["paper"], (-1, ""))[0]:
            disc[c["paper"]] = (d, c["metric"])
    one = sorted((i for i in order if outcomes[i]["outcome"] in ("partially reproduced", "not reproduced") and i in disc),
                 key=lambda i: (-disc[i][0], order.index(i)))
    two = sorted((i for i in order if outcomes[i]["outcome"] == "reproduced"), key=lambda i: (-DATASETS[i], order.index(i)))
    facts = read(ROOT / "attempts/deep-dive-feasibility.json") if (ROOT / "attempts/deep-dive-feasibility.json").exists() else {}

    def assess(i):
        f = facts.get(i)
        if f is None:
            return None
        job, cost = billed(i, outcomes[i]["log"])
        complete = job["exit_code"] == 0 and f["complete"]
        if f.get("probe_cost_per_seed") is not None:
            per_seed = Decimal(str(f["probe_cost_per_seed"]))
            replicate = per_seed * f["seeds_in_claim"]
        else:
            per_seed = cost / f["seeds_in_run"]
            replicate = cost
        estimate = (Decimal("1.25") * (3 * per_seed + replicate)).quantize(Decimal("0.0001"))
        ok = complete and estimate <= BUDGET
        return dict(billed_run_usd=str(cost), exit_code=job["exit_code"], per_seed_usd=str(per_seed.quantize(Decimal("0.0001"))),
                    estimate_usd=str(estimate), feasible=ok, basis=f["basis"])

    print("Deep dive one ranking (partial or not reproduced, by D):")
    rows1 = []
    for i in one:
        a = assess(i)
        rows1.append(dict(paper=i, D=disc[i][0], metric=disc[i][1], outcome=outcomes[i]["outcome"], feasibility=a))
        print(f"  {i} D={disc[i][0]:.2f} ({disc[i][1]}) {outcomes[i]['outcome']} -> {a and (a['feasible'], a['estimate_usd'])}")
    print("Deep dive two ranking (reproduced, by public datasets):")
    rows2 = []
    for i in two:
        a = assess(i)
        rows2.append(dict(paper=i, datasets=DATASETS[i], feasibility=a))
        print(f"  {i} datasets={DATASETS[i]} -> {a and (a['feasible'], a['estimate_usd'])}")
    if write:
        first = next(r["paper"] for r in rows1 if r["feasibility"] and r["feasibility"]["feasible"])
        second = next((r["paper"] for r in rows2 if r["feasibility"] and r["feasibility"]["feasible"]), None)
        if second is None:
            second = next(r["paper"] for r in rows1 if r["paper"] != first and r["feasibility"] and r["feasibility"]["feasible"])
        out = dict(rule="PROTOCOL.md amendment of 2026-11-28", selected=[first, second], deep_dive_one=rows1, deep_dive_two=rows2)
        (ROOT / "results/meta/deep-dive-selection.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print("selected", first, second)


if __name__ == "__main__":
    main("--write" in sys.argv)
