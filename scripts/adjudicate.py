"""Adjudicate registered comparisons from retained, successful Modal output."""
import json
import math
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def adjudicate(ident):
    recipe = ROOT/"attempts"/ident
    out = ROOT/"results"/ident
    spec = json.loads((recipe/"registration.json").read_text(encoding="utf-8-sig"))
    runs = sorted((json.loads(f.read_text()) for f in out.glob(ident+"-*.json")),
                  key=lambda r:r["requested_utc"])
    job = runs[-1]
    log = out/(job["purpose"]+".log")
    content = log.read_text(encoding="utf-8")
    if job.get("exit_code") != 0:
        stop_path = recipe / "stopping.json"
        if not stop_path.exists():
            raise ValueError("Review the failed log before adjudicating")
        rule = json.loads(stop_path.read_text())
        assert job["purpose"] == rule["run"] and job["exit_code"] == rule["exit_code"]
        assert all(re.search(p,content,re.M) for p in rule["evidence_patterns"])
        result=dict(id=ident,outcome="could not run",claimed=spec["published"],measured=None,
                    log=log.name,run_history=[r["purpose"] for r in runs],deviations=rule["notes"],
                    seconds=sum(r["client_elapsed_s"] for r in runs),
                    cost_estimate_usd=sum(float(r["gross_cost_estimate_usd"]) for r in runs))
        (out/"outcome.json").write_text(json.dumps(result,indent=2)+"\n")
        print(ident,result["outcome"],rule["notes"][0])
        return
    target = spec["published"]
    notes = []
    if ident == "WGqibe5H3W":
        fields = {"coverage": "coverage", "pi width": "pi_width", "winkler": "winkler"}
        measured = {fields[k]: float(v) for k, v in re.findall(
            r"Average test (coverage|pi width|winkler):\s*([-+0-9.eE]+)", content)}
        target = spec["published"]["ResCP"]
        tol = {k: .01 if k == "coverage" else abs(v)*.05 for k,v in target.items()}
        directions = []
        notes = ["Released environment and source, Modal CPU and seed 0. No matched SCP entry point was found. The published seed count is unspecified."]
    elif ident == "aJ3tiX1Tu4":
        fields = {"coverage gap": "coverage_gap", "size reduction": "size_reduction"}
        measured = {fields[k]: float(v) for k,v in re.findall(r"^(coverage gap|size reduction):([-+0-9.eE]+)\s*$", content, re.M)}
        tol = spec["tolerance"]
        directions = [measured["size_reduction"] > 0]
        notes = ["Reanalysis of the 60 released split records on CPU."]
    elif ident == "Bt1vnCnAVS":
        measured = {}
        for key, raw in re.findall(r"^times (\S+) (\[.*\])$",content,re.M):
            values=json.loads(raw)
            assert len(values)==100 and all(math.isfinite(x) and x>0 for x in values)
            measured[key]=10**statistics.median(math.log10(x) for x in values)
        tol={k:max(.05*abs(v),0) for k,v in target.items()}
        directions=[measured[k]<measured[k.replace("LOO-StabCP","RO-StabCP")] for k in target if "LOO-" in k]
        notes=["Full simulator stopped at the registered 60-second limit. Paired driver preserved seed, data generation, split draws, algorithm code and internal timers. CPU hardware differs from the paper."]
    else:
        measured=json.loads(re.findall(r"^measured (\{.*\})$",content,re.M)[-1])
        tol=spec["tolerance"]
        directions=[bool(int(x)) for x in re.findall(r"^direction ([01])$",content,re.M)]
        if ident == "QUj0KuCumD":
            for run in runs:
                raw=(out/(run["purpose"]+".log")).read_text(encoding="utf-8")
                for model,horizon,v in re.findall(r"^cell (\w+) (\d+) ([-+0-9.eE]+)$",raw,re.M):
                    measured[model+"/"+horizon]=float(v)
                for model,v in re.findall(r"^parameter count (\w+) (\d+)$",raw,re.M):
                    measured[model+"/params"]=int(v)
            directions=[all(measured["MixLinear/"+k]<measured["SparseTSF/"+k]
                            for k in ("96","192","336","720","params"))]
            notes=[spec["recovery"],spec["continuation"]]
        if ident=="9tKC0YM8sX":
            notes=["Recomputed fits from the authors' per-graph counts. The naive reference has 2^n calls by enumeration."]
        if ident=="qetBM8nLkf":
            notes=["Rank reanalysis on released per-dataset scores. Missing classifiers tied below observed F1; see the registered sensitivity analysis."]
    missing = set(target) - set(measured)
    assert not (set(measured) - set(target))
    assert missing <= set(spec.get("allowed_missing", []))
    assert measured and all(math.isfinite(v) for v in measured.values())
    within={k:abs(v-target[k])<=tol[k] for k,v in measured.items()}
    if directions and not all(directions):
        outcome="not reproduced"
    elif all(within.values()) and not missing:
        outcome="reproduced"
    elif any(within.values()) or directions:
        outcome="partially reproduced"
    else:
        outcome="not reproduced"
    result=dict(id=ident,outcome=outcome,claimed=target,measured=measured,within_tolerance=within,
                directions=directions,seconds=sum(r["client_elapsed_s"] for r in runs),
                cost_estimate_usd=sum(float(r["gross_cost_estimate_usd"]) for r in runs),
                log=log.name,run_history=[r["purpose"] for r in runs],deviations=notes)
    if missing:
        result["unmeasured"] = sorted(missing)
        result["deviations"].append(spec["missing_reason"])
    if ident == "iOMnn1hSBO":
        result["deviations"].append(spec["recovery"])
    if ident == "WGqibe5H3W":
        result.update(claimed=spec["published"], measured={"ResCP": measured, "SCP": None},
                      outcome="partially reproduced" if any(within.values()) else "not reproduced")
        historical = [json.loads(line) for line in (out/"commands.jsonl").read_text().splitlines()]
        result["seconds"] += sum(r["seconds"] for r in historical)
        result["local_setup_seconds"] = sum(r["seconds"] for r in historical)
    (out/"outcome.json").write_text(json.dumps(result,indent=2)+"\n")
    print(ident,result["outcome"],measured)


if __name__=="__main__":
    adjudicate(sys.argv[1])
