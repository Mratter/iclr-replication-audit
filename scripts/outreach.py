"""Draft (never send) a note to the authors of each paper whose numbers did not fully match."""
import json
import sys
from pathlib import Path

from check import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from selection import active_draw  # noqa: E402


def flat(d, prefix=""):
    for k, v in (d or {}).items():
        if isinstance(v, dict):
            yield from flat(v, prefix + k + "/")
        else:
            yield prefix + k, v


def main():
    out = ROOT / "outreach"
    out.mkdir(exist_ok=True)
    made = []
    for row in active_draw(ROOT):
        ident = row["id"]
        path = ROOT / "results" / ident / "outcome.json"
        if not path.exists():
            continue
        res = json.loads(path.read_text(encoding="utf-8"))
        if res["outcome"] == "reproduced":
            continue
        reg = json.loads((ROOT / "attempts" / ident / "registration.json").read_text(encoding="utf-8-sig"))
        repo = reg.get("repo") or reg.get("repository", "")
        measured = dict(flat(res.get("measured")))
        within = res.get("within_tolerance") or {}
        lines = [f"# Draft note to the authors ({ident})", "",
                 "Status: DRAFT. Not sent. The owner reviews every result before any contact.", "",
                 "Dear authors,", "",
                 "We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers "
                 "that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one "
                 "headline comparison and did not obtain a full match. That is a fact about one attempt in our "
                 "environment, and we would value your view on what might differ.", "",
                 "## What we ran", "",
                 f"- Paper: {reg.get('source', '')}",
                 f"- Code: {repo} at commit `{reg.get('revision', '')}`",
                 f"- Claim tested: {reg.get('claim') or reg.get('tolerance', '')}",
                 f"- Data and settings: {reg.get('data', '')}",
                 "- Environment: an isolated Modal container built from the release instructions "
                 "(the exact script is attempts/" + ident + "/cloud.sh in our audit repository).", "",
                 f"## Outcome: {res['outcome']}", ""]
        if res.get("measured"):
            lines += ["| Quantity | Paper | Our run | Within tolerance |", "|---|---|---|---|"]
            for k, v in flat(res["claimed"]):
                m = measured.get(k)
                w = within.get(k, within.get(k.split("/", 1)[-1]))
                lines.append(f"| {k} | {v} | {'not measured' if m is None else f'{m:.6g}'} | {'' if w is None else ('yes' if w else 'no')} |")
            lines.append("")
        lines += ["## Changes and limits on our side", ""]
        lines += [f"- {d}" for d in res.get("deviations", [])] or ["- None recorded."]
        ext_path = ROOT / "results/extended" / ident / "outcome.json"
        if ext_path.exists():
            ext = json.loads(ext_path.read_text(encoding="utf-8"))
            lines += ["", "## Rerun with an extended allowance", "",
                      f"The registered outcome above was obtained under a $1-per-paper cloud allowance. A later rerun with a larger allowance gave: **{ext['extended_outcome']}**. The registered outcome stands as recorded; the rerun is reported beside it."]
            if ext.get("reason"):
                lines.append(f"- {ext['reason']}")
        dd = ROOT / "results/deep-dives" / ident / "summary.json"
        if ident == "GBWkRRJrdu" and dd.exists():
            s = json.loads(dd.read_text(encoding="utf-8"))
            m = s["mean_eight_seeds"]
            lines += ["", "## Follow-up across eight seeds", "",
                      f"With your five seeds plus seeds 0, 1 and 2, the mean final regrets were GenBO {m['genbo']:.3f}, VSD {m['vsd']:.3f}, CbAS {m['cbas']:.3f} and random mutation {m['randmut']:.3f}. GenBO's advantage over random mutation and CbAS held. VSD stayed above GenBO. With five rounds instead of ten, GenBO beat random mutation and CbAS on every seed. We used the release's VSD defaults: were the Table 4 VSD numbers produced with a different variant or settings?"]
        lines += ["", "## Questions", "",
                  "1. Do the commit, data source and settings above match those behind the reported numbers?",
                  "2. Are there seeds, preprocessing steps or files that the release does not include?",
                  "3. If a value differs, is there a known source of variation we should account for?", "",
                  "Thank you for releasing your code. [Owner name and contact to be added by the owner.]", ""]
        (out / f"{ident}.md").write_text("\n".join(lines), encoding="utf-8")
        made.append(ident)
    print("drafted", len(made), "notes:", " ".join(made))


if __name__ == "__main__":
    main()
