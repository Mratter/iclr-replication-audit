"""Summarise deep-dive and extended-allowance runs from their retained logs, applying each registered rule.

Writes results/deep-dives/<id>/summary.json and results/extended/<id>/outcome.json.
Registered outcomes in results/<id>/outcome.json are read, never written.
"""
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTCOMES = ("reproduced", "partially reproduced", "not reproduced", "could not run")


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def runs(folder):
    """Completed journals in a stage folder, oldest first, each with its log text."""
    out = []
    for j in sorted(Path(folder).glob("*.json"), key=lambda p: read(p)["requested_utc"]):
        r = read(j)
        if "finished_utc" in r:
            r["text"] = j.with_suffix(".log").read_text(encoding="utf-8")
            out.append(r)
    return out


def latest_ok(folder):
    done = [r for r in runs(folder) if r["exit_code"] == 0]
    return done[-1] if done else None


def classify(target, measured, tol, directions):
    """PROTOCOL.md outcome text; a reversal is decisive only with complete measurements."""
    missing = set(target) - set(measured)
    within = {k: abs(measured[k] - target[k]) <= tol[k] for k in measured}
    if directions and not all(directions) and not missing:
        return "not reproduced", within, sorted(missing)
    if all(within.values()) and not missing and (not directions or all(directions)):
        return "reproduced", within, sorted(missing)
    if any(within.values()) or (directions and all(directions)):
        return "partially reproduced", within, sorted(missing)
    return "not reproduced", within, sorted(missing)


# ---------------------------------------------------------------- deep dive one: GenBO
def genbo():
    ident = "GBWkRRJrdu"
    reg = read(ROOT / "attempts" / ident / "registration.json")
    tol, target = reg["tolerance"], reg["published"]
    attempt = (ROOT / "results" / ident / "GBWkRRJrdu-c942ed0748.log").read_text(encoding="utf-8")
    paper_seeds = [42, 666, 121, 11, 391]
    regret = {}
    for solver, vals in re.findall(r"^(genbo|randmut|vsd|cbas) (\[.*\])$", attempt, re.M):
        for seed, v in zip(paper_seeds, json.loads(vals)):
            regret[solver, seed] = float(v)

    def parse(text):
        got = {}
        for solver, seed, v, n in re.findall(r"^regret (\w+) (\d+) ([-0-9.]+) evaluations (\d+)$", text, re.M):
            key = (solver, int(seed))
            assert got.get(key, (float(v), int(n))) == (float(v), int(n)), key
            got[key] = (float(v), int(n))
        return got

    seeds_run = latest_ok(ROOT / "results/deep-dives" / ident / "seeds")
    fresh = parse(seeds_run["text"]) if seeds_run else {}
    all_seeds = paper_seeds + [0, 1, 2]
    for k, (v, n) in fresh.items():
        assert n == 64 + 10 * 8, (k, n)
        regret[k] = v
    first_seed2 = parse(runs(ROOT / "results/deep-dives" / ident / "seeds")[0]["text"])
    solvers = ["genbo", "randmut", "cbas", "vsd"]
    complete = all((s, x) in regret for s in solvers for x in all_seeds)
    table = {s: {str(x): regret.get((s, x)) for x in all_seeds} for s in solvers}
    summary = dict(paper=ident, seeds=all_seeds, per_seed_regret=table, complete=complete,
                   seed2_first_run={s: first_seed2.get((s, 2), (None,))[0] for s in solvers},
                   seed2_rerun={s: regret.get((s, 2)) for s in solvers})
    if complete:
        m8 = {s: statistics.mean(regret[s, x] for x in all_seeds) for s in solvers}
        m3 = {s: statistics.mean(regret[s, x] for x in (0, 1, 2)) for s in solvers}
        summary.update(mean_paper_seeds={s: statistics.mean(regret[s, x] for x in paper_seeds) for s in solvers},
                       mean_fresh_seeds=m3, mean_eight_seeds=m8,
                       within_tolerance_eight={s: abs(m8[s] - target[s]) <= tol[s] for s in solvers},
                       relations_eight={"genbo<randmut": m8["genbo"] < m8["randmut"], "genbo<cbas": m8["genbo"] < m8["cbas"],
                                        "genbo>=vsd (paper's 'not VSD')": m8["genbo"] >= m8["vsd"]},
                       sd_eight={s: statistics.stdev(regret[s, x] for x in all_seeds) for s in solvers})
    ext_run = latest_ok(ROOT / "results/deep-dives" / ident / "extension")
    if ext_run:
        e = parse(ext_run["text"])
        if all((s, x) in e for s in solvers for x in all_seeds):
            assert all(n == 64 + 5 * 8 for _, n in e.values())
            r5 = {s: {x: e[s, x][0] for x in all_seeds} for s in solvers}
            m = {s: statistics.mean(r5[s].values()) for s in solvers}
            def pair(c):
                lower = sum(r5["genbo"][x] < r5[c][x] for x in all_seeds)
                not_worse = sum(r5["genbo"][x] <= r5[c][x] for x in all_seeds)
                return dict(genbo_strictly_lower=lower, genbo_not_worse=not_worse)
            pr, pc = pair("randmut"), pair("cbas")
            means_strict = m["genbo"] < m["randmut"] and m["genbo"] < m["cbas"]
            reversed_or_tied = m["genbo"] >= m["randmut"] or m["genbo"] >= m["cbas"]
            if means_strict and pr["genbo_not_worse"] >= 6 and pc["genbo_not_worse"] >= 6:
                verdict = "H1 holds"
            elif reversed_or_tied:
                verdict = "H1 fails"
            else:
                verdict = "inconclusive"
            summary["extension_T5"] = dict(per_seed_regret={s: {str(x): r5[s][x] for x in all_seeds} for s in solvers},
                                           mean_eight_seeds=m, paired_vs_randmut=pr, paired_vs_cbas=pc,
                                           genbo_vs_vsd_descriptive=pair("vsd"), decision=verdict,
                                           seed2_first_run_seen=dict(genbo=1.0, randmut=4.0, vsd=2.0, cbas=2.0))
        else:
            summary["extension_T5"] = dict(decision="incomplete", seeds_recorded=len(e))
    return summary


# ---------------------------------------------------------------- deep dive two: GraphSHAP-IQ
def graphshap():
    ident = "9tKC0YM8sX"
    reg = read(ROOT / "attempts" / ident / "registration.json")
    out = dict(paper=ident)
    r = latest_ok(ROOT / "results/deep-dives" / ident / "regenerate")
    if r:
        rows = {int(k): dict(rows=int(n), equal=int(e), released=int(rel)) for k, n, e, rel in
                re.findall(r"^exact_match depth (\d) rows (\d+) equal_budget_rows (-?\d+) released_rows (\d+)$", r["text"], re.M)}
        fits = {int(k): dict(seconds=float(s), graphs=int(g), groups=int(gr), r2=float(r2), share_below_naive=float(sh))
                for k, s, g, gr, r2, sh in re.findall(r"^depth (\d) seconds ([0-9.]+) graphs (\d+) size_groups (\d+) r2 (\S+) share_groups_below_naive (\S+)$", r["text"], re.M)}
        out["regenerate"] = dict(exact_match=rows, fits=fits, billed_estimate_usd=r["gross_cost_estimate_usd"],
                                 within_tolerance={str(k): abs(v["r2"] - reg["published"][str(k)]) <= reg["tolerance"][str(k)] for k, v in fits.items()})
    e = latest_ok(ROOT / "results/deep-dives" / ident / "extension")
    if e:
        fits = {int(k): dict(seconds=float(s), graphs=int(g), groups=int(gr), r2=float(r2), share_below_naive=float(sh))
                for k, s, g, gr, r2, sh in re.findall(r"^depth (\d) seconds ([0-9.]+) graphs (\d+) size_groups (\d+) r2 (\S+) share_groups_below_naive (\S+)$", e["text"], re.M)}
        ok = [d in fits and fits[d]["r2"] >= 0.722 and fits[d]["share_below_naive"] == 1.0 for d in (5, 6)]
        verdict = "H1 holds" if all(ok) else "H1 fails" if all(d in fits for d in (5, 6)) else "inconclusive (depth unmeasured)"
        medians = {int(k): json.loads(v) for k, v in re.findall(r"^medians (\d) (\{.*\})$", e["text"], re.M)}
        out["extension_depth"] = dict(fits=fits, medians=medians, decision=verdict)
    return out


# ---------------------------------------------------------------- extended-allowance outcomes
def extended():
    res = {}
    # ANaGRAM
    ident = "o1IiiNIoaA"
    reg = read(ROOT / "attempts" / ident / "registration.json")
    base = read(ROOT / "results" / ident / "outcome.json")
    tried = runs(ROOT / "results/extended" / ident / "lbfgs")
    r = [x for x in tried if re.search(r"^completed_method lbfgs ", x["text"], re.M)]
    if tried and not r:
        compiles = [float(m) * 60 + float(s) for m, s in re.findall(r"The operation took (\d+)m([0-9.]+)s", tried[-1]["text"])]
        res[ident] = dict(id=ident, registered_outcome=base["outcome"], extended_outcome=base["outcome"] + " (no new measurement)",
                          measured=base["measured"], runs=[x["purpose"] for x in tried], lbfgs_seeds_finished=0,
                          xla_compile_seconds=compiles,
                          reason="No L-BFGS seed finished within the 12,000-second ceiling (exit 124). The first seed never got past XLA compilation of its scan, and each recompilation took longer than the last. A plausible cause is our own environment: the release does not pin JAX, and the audit chose jax 0.4.35.",
                          both_ways="Under PROTOCOL.md's text, a reversal is 'not reproduced' only with complete measurements; L-BFGS is unmeasured, so the outcome stays 'partially reproduced'. ENGD (median 1.07e-6) already beats ANaGRAM (7.80e-6) in a complete measurement, so any L-BFGS value would complete the set with a reversal and give 'not reproduced'. The adjudicator as first written (direction checked before completeness) also gives 'not reproduced'. The complete-measurement condition was added on 27-28 November after this paper's log had been read (commit 583d56c).")
    if r:
        errs, times = json.loads(re.findall(r"^completed_method lbfgs (\[.*\])$", r[-1]["text"], re.M)[-1])
        assert len(errs) == len(times) == 10
        m = dict(base["measured"], lbfgs=statistics.median(errs), **{"seconds/lbfgs": statistics.median(times)})
        dirs = [all(m["anagram"] < m[k] for k in ("adam", "sgd", "lbfgs", "engd"))]
        outcome, within, missing = classify(reg["published"], m, reg["tolerance"], dirs)
        res[ident] = dict(id=ident, registered_outcome=base["outcome"], extended_outcome=outcome, measured=m,
                          within_tolerance=within, directions=dirs, unmeasured=missing, lbfgs_seeds=errs, lbfgs_times=times,
                          runs=[x["purpose"] for x in runs(ROOT / "results/extended" / ident / "lbfgs")],
                          note="scripts/adjudicate.py's complete-measurement condition was added on 27-28 November after the ANaGRAM log had been read (commit 583d56c).")
    # SIL
    ident = "TbTJJNjumY"
    reg = read(ROOT / "attempts" / ident / "registration.json")
    base = read(ROOT / "results" / ident / "outcome.json")
    m = dict(base["measured"])
    got = []
    for b in ("prc50", "prc100"):
        rr = latest_ok(ROOT / "results/extended" / ident / b)
        if rr:
            for name, oracle, cost, gap in re.findall(r"^completed_policy (\w+) (\S+) (\S+) (\S+)$", rr["text"], re.M):
                assert abs(float(oracle) - m["oracle"]) < 1e-6
                m[name + "/cost"], m[name + "/gap"] = float(cost), float(gap)
            got.append(rr["purpose"])
    tried = [x for b in ("prc50", "prc100") for x in runs(ROOT / "results/extended" / ident / b)]
    if tried and not got:
        res[ident] = dict(id=ident, registered_outcome=base["outcome"], extended_outcome=base["outcome"] + " (no new measurement)",
                          measured=m, runs=[x["purpose"] for x in tried],
                          reason="Neither pass finished. PRC-50 hit Modal's 2,400 s sandbox limit and returned no output. PRC-100 reached its 3,300 s limit (exit 124) while starting batch 6 of 16 after 54 minutes, so a full pass needs about 2.5 to 3 T4-hours, and PRC-50 roughly half that. Together that is far above the $1.50 extended per-paper ceiling. Not rerun.")
    if got:
        order = [m[k + "/cost"] for k in ("greedy", "prc10", "prc50", "prc100") if k + "/cost" in m]
        dirs = [all(a > b for a, b in zip(order, order[1:]))] if len(order) == 4 else ([False] if any(a <= b for a, b in zip(order, order[1:])) else [])
        outcome, within, missing = classify(reg["published"], m, reg["tolerance"], dirs)
        res[ident] = dict(id=ident, registered_outcome=base["outcome"], extended_outcome=outcome, measured=m,
                          within_tolerance=within, directions=dirs, unmeasured=missing, runs=got)
    # UnitSphere
    ident = "OIvg3MqWX2"
    reg = read(ROOT / "attempts" / ident / "registration.json")
    base = read(ROOT / "results" / ident / "outcome.json")
    rr = [x for x in runs(ROOT / "results/extended" / ident / "comenet")]
    if rr:
        m = dict(base["measured"])
        for key, raw in re.findall(r"^ten trials (\S+) (\[.*\])$", rr[-1]["text"], re.M):
            v = json.loads(raw)
            assert len(v) == 10
            m[key] = statistics.mean(float(x) for x in v)
        lead = "empnn/unitsphere"
        others = [v for k, v in m.items() if k != lead]
        dirs = [all(m[lead] < v for v in others)] if all(k in m for k in reg["published"]) else ([False] if any(v <= m[lead] for v in others) else [])
        outcome, within, missing = classify(reg["published"], m, reg["tolerance"], dirs)
        res[ident] = dict(id=ident, registered_outcome=base["outcome"], extended_outcome=outcome, measured=m,
                          within_tolerance=within, directions=dirs, unmeasured=missing, runs=[x["purpose"] for x in rr],
                          exit_code=rr[-1]["exit_code"])
    # LinearRAG
    ident = "mCtfkypdm6"
    base = read(ROOT / "results" / ident / "outcome.json")
    rr = runs(ROOT / "results/extended" / ident / "gpu")
    if rr:
        t = rr[-1]["text"]
        meas = re.findall(r"^measured (\{.*\})$", t, re.M)
        stages = re.findall(r"^(spacy_prefer_gpu .*|ner_seconds .*|index_done .*|retrieval_done .*)$", t, re.M)
        if meas and rr[-1]["exit_code"] == 0:
            m = json.loads(meas[-1])
            outcome = "reproduced" if all(v == 0 for v in m.values()) else "not reproduced"
        else:
            m, outcome = None, "could not run"
        res[ident] = dict(id=ident, registered_outcome=base["outcome"], extended_outcome=outcome, measured=m,
                          stages=sorted(set(stages), key=stages.index), exit_code=rr[-1]["exit_code"], runs=[x["purpose"] for x in rr])
    res["VDg6Pv4S3v"] = dict(id="VDg6Pv4S3v", registered_outcome=read(ROOT / "results/VDg6Pv4S3v/outcome.json")["outcome"],
                             extended_outcome="not attempted",
                             reason="Pretraining projects to at least 2,248 and about 4,500 T4-seconds before adaptation. One $1 job buys about 3,900 seconds, and splitting the release's single training loop across jobs would change its procedure (PROTOCOL.md amendment of 2026-11-28).")
    return res


def main():
    g = genbo()
    (ROOT / "results/deep-dives/GBWkRRJrdu/summary.json").write_text(json.dumps(g, indent=2) + "\n")
    s = graphshap()
    (ROOT / "results/deep-dives/9tKC0YM8sX/summary.json").write_text(json.dumps(s, indent=2) + "\n")
    e = extended()
    for k, v in e.items():
        d = ROOT / "results/extended" / k
        d.mkdir(parents=True, exist_ok=True)
        (d / "outcome.json").write_text(json.dumps(v, indent=2) + "\n")
    print(json.dumps(dict(genbo={k: g.get(k) for k in ("mean_eight_seeds", "relations_eight", "complete")},
                          genbo_ext=(g.get("extension_T5") or {}).get("decision"),
                          graphshap={k: (v.get("decision") if isinstance(v, dict) and "decision" in v else None) for k, v in s.items()},
                          extended={k: v["extended_outcome"] for k, v in e.items()}), indent=1))


if __name__ == "__main__":
    main()
