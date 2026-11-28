"""Aggregate retained audit evidence. Run from any directory with the reporting Python."""
import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from check import OUTCOMES, ROOT
from selection import active_draw


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def wilson(k, n, z=1.959963984540054):
    """Two-sided 95% Wilson score interval for k successes in n trials."""
    if not n:
        return None, None
    p = k / n
    centre = (p + z*z/(2*n)) / (1 + z*z/n)
    half = z * ((p*(1-p)/n + z*z/(4*n*n)) ** .5) / (1 + z*z/n)
    return max(0.0, centre-half), min(1.0, centre+half)


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def scalars(values, prefix=""):
    for key, value in values.items():
        name = prefix + key
        if isinstance(value, dict):
            yield from scalars(value, name + "/")
        elif value is not None:
            yield name, value


def margins(ident, registration):
    if ident == "WGqibe5H3W":
        return {k: .01 if k.endswith("/coverage") else .05 * abs(v)
                for k, v in scalars(registration["published"])}
    if ident == "Bt1vnCnAVS":
        return {k: .05 * abs(v) for k, v in registration["published"].items()}
    return registration["tolerance"]


def analyze(root=ROOT):
    out = root / "results/meta"
    out.mkdir(exist_ok=True)
    observed = defaultdict(Decimal)
    for row in read(root / "results/billing.json")["rows"]:
        observed[row["object_id"]] += Decimal(row["cost"])
    attempts, comparisons = [], []
    for position, selected in enumerate(active_draw(root), 1):
        ident = selected["id"]
        folder = root / "results" / ident
        jobs = sorted((read(f) for f in folder.glob(ident + "-*.json")), key=lambda r:r["requested_utc"])
        finished = [r for r in jobs if "finished_utc" in r]
        outcome_path = folder / "outcome.json"
        result = read(outcome_path) if outcome_path.exists() else {}
        category = result.get("outcome", "started, unfinished" if jobs else "unstarted")
        charge = sum((observed[r["app_id"]] for r in finished if r["app_id"] in observed), Decimal(0))
        pending = sum(r["app_id"] not in observed and not r.get("provisioning_failure") for r in jobs)
        seconds = sum(r["client_elapsed_s"] for r in finished) + result.get("local_setup_seconds", 0)
        attempts.append(dict(position=position, area=selected["area"], paper=ident, outcome=category,
                             submissions=len(jobs), elapsed_completed_s=round(seconds, 3), billed_usd=charge,
                             unresolved_bills=pending, evidence=result.get("log","")))
        if not result:
            continue
        assert (folder / result["log"]).is_file()
        registration = read(root / "attempts" / ident / "registration.json")
        target = dict(scalars(result["claimed"]))
        measured = dict(scalars(result["measured"] or {}))
        tolerance = margins(ident, registration)
        for key, paper_value in target.items():
            observed_value = measured.get(key)
            margin = tolerance[key]
            z = abs(observed_value - paper_value) / margin if observed_value is not None else None
            comparisons.append(dict(paper=ident, metric=key, published=paper_value, measured=observed_value,
                                    tolerance=margin, absolute_discrepancy_over_tolerance=z))
    fields = ["position","area","paper","outcome","submissions","elapsed_completed_s","billed_usd","unresolved_bills","evidence"]
    write_csv(out/"attempts.csv",fields,attempts)
    write_csv(out/"comparisons.csv",["paper","metric","published","measured","tolerance","absolute_discrepancy_over_tolerance"],comparisons)
    rates = []
    for group in ["all", *dict.fromkeys(r["area"] for r in attempts)]:
        counts = Counter(r["outcome"] for r in attempts if group == "all" or r["area"] == group)
        attempted = sum(counts.values()) - counts["unstarted"]
        for category in OUTCOMES:
            low, high = wilson(counts[category], attempted)
            rates.append(dict(area=group, outcome=category, count=counts[category], attempted=attempted,
                              fraction_of_attempts=counts[category]/attempted if attempted else None,
                              wilson95_low=low, wilson95_high=high,
                              started_unfinished=counts["started, unfinished"], unstarted=counts["unstarted"]))
    write_csv(out/"rates.csv",list(rates[0]),rates)
    predictors(root, attempts)
    return attempts, comparisons, rates


def predictors(root, attempts):
    """Cross-tabulate outcomes against the committed per-paper coding in attempts/codes.json."""
    path = root / "attempts/codes.json"
    if not path.exists():
        return
    codes = read(path)
    by_paper = {r["paper"]: r for r in attempts}
    assert set(codes) == set(by_paper), "every attempted paper needs exactly one coding"
    rows = []
    for dimension in ("workload", "inputs", "release_complete"):
        for value in sorted({c[dimension] for c in codes.values()}):
            group = [by_paper[k]["outcome"] for k, c in codes.items() if c[dimension] == value]
            rows.append(dict(dimension=dimension, value=value, papers=len(group),
                             **{o: group.count(o) for o in OUTCOMES}))
    submissions = lambda k: by_paper[k]["submissions"]
    for value, test in (("1", lambda n: n == 1), ("2", lambda n: n == 2), ("3 or more", lambda n: n >= 3)):
        group = [by_paper[k]["outcome"] for k in codes if test(submissions(k))]
        rows.append(dict(dimension="modal_submissions", value=value, papers=len(group),
                         **{o: group.count(o) for o in OUTCOMES}))
    stopped = [by_paper[k]["outcome"] for k, c in codes.items() if c.get("allowance_stopped")]
    rows.append(dict(dimension="allowance_or_time_limit_stopped_part_of_claim", value="yes", papers=len(stopped),
                     **{o: stopped.count(o) for o in OUTCOMES}))
    causes = Counter(c for code in codes.values() for c in code["causes"])
    for cause, n in sorted(causes.items(), key=lambda kv: (-kv[1], kv[0])):
        rows.append(dict(dimension="cause", value=cause, papers=n, **dict.fromkeys(OUTCOMES, "")))
    write_csv(root/"results/meta/predictors.csv", ["dimension", "value", "papers", *OUTCOMES], rows)


def plot(attempts):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    groups=list(dict.fromkeys(r["area"] for r in attempts))
    cats=[*OUTCOMES, "started, unfinished", "unstarted"]
    fig, ax=plt.subplots(figsize=(8.2,3.7), layout="constrained")
    left=[0]*len(groups)
    colors=["#276749","#63a88a","#b74937","#776799","#d5b168","#e4e6e8"]
    for cat, color in zip(cats, colors):
        vals=[sum(r["outcome"]==cat and r["area"]==g for r in attempts) for g in groups]
        ax.barh(groups,vals,left=left,color=color,label=cat)
        left=[s+n for s,n in zip(left,vals)]
    ax.set_xlabel("Papers in the frozen draw, including activated reserves")
    ax.invert_yaxis()
    ax.set_xticks(range(max(left)+1))
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.29),frameon=False,ncol=3,fontsize=8)
    ax.spines[["top","right","left"]].set_visible(False)
    fig.savefig(ROOT/"results/meta/outcomes.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    attempts, comparisons, rates=analyze()
    plot(attempts)
    print(dict(Counter(r["outcome"] for r in attempts)))
