"""Adjudicate registered comparisons from retained, successful Modal output."""
import json
import math
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def graph_scores(out, runs):
    groups={"P":{"Connected","Diameter","Distance","Neighbor"},
            "NP":{"GED","TSP","MCP","MCS","MIS","MVC"}}
    cells={}
    for job in runs:
        raw=(out/(job["purpose"]+".log")).read_text(encoding="utf8")
        for size,task,values in re.findall(r"^finished_task (easy|hard) (\w+) metrics (\[.*\])$",raw,re.M):
            rows=json.loads(values)
            assert len(rows)==10 and all(r[0]==task and len(r)==9 for r in rows)
            for row in rows:
                k=(size,task,row[1])
                assert k not in cells or cells[k]==row[7], k
                cells[k]=row[7]
    measured={}
    for group,tasks in groups.items():
        for size in ("easy","hard"):
            for model in sorted({k[2] for k in cells}):
                if all((size,t,model) in cells for t in tasks):
                    measured[f"{group}/{model}/{size}"]=statistics.mean(cells[size,t,model] for t in tasks)
    return measured


def adjudicate(ident):
    recipe = ROOT/"attempts"/ident
    out = ROOT/"results"/ident
    spec = json.loads((recipe/"registration.json").read_text(encoding="utf-8-sig"))
    runs = sorted((json.loads(f.read_text()) for f in out.glob(ident+"-*.json")),
                  key=lambda r:r["requested_utc"])
    job = runs[-1]
    log = out/(job["purpose"]+".log")
    content = log.read_text(encoding="utf-8")
    rule = {}
    if job.get("exit_code") != 0:
        stop_path = recipe / "stopping.json"
        if not stop_path.exists():
            raise ValueError("Review the failed log before adjudicating")
        rule = json.loads(stop_path.read_text())
        assert job["purpose"] == rule["run"] and job["exit_code"] == rule["exit_code"]
        assert all(re.search(p,content,re.M) for p in rule["evidence_patterns"])
        if rule.get("partial_metrics"):
            assert rule["partial_metrics"]==ident
        else:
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
    elif rule.get("parse") == "completed_method_medians":
        # A resource stop: apply the registered median aggregation to methods whose ten seeds all finished.
        measured = {}
        for method, raw in re.findall(r"^completed_method (\w+) (\[.*\])$", content, re.M):
            errs, times = json.loads(raw)
            assert len(errs) == len(times) == 10
            measured[method] = statistics.median(errs)
            measured["seconds/"+method] = statistics.median(times)
        tol = spec["tolerance"]
        lead, rivals = rule["direction"]["lower"], rule["direction"]["than"]
        seen = [measured[lead] < measured[m] for m in rivals if m in measured]
        # A measured reversal fails the strict comparison; an unmeasured rival leaves it undetermined.
        directions = [False] if not all(seen) else []
        notes = list(rule["notes"])
    elif rule.get("parse") == "completed_policy":
        # A resource stop: keep only search budgets whose 128-instance means were printed by the driver.
        measured = {}
        for name, oracle, cost, gap in re.findall(r"^completed_policy (\w+) (\S+) (\S+) (\S+)$", content, re.M):
            measured["oracle"] = float(oracle)
            measured[name+"/cost"] = float(cost)
            measured[name+"/gap"] = float(gap)
        tol = spec["tolerance"]
        order = [measured[k+"/cost"] for k in rule["direction"]["decreasing"] if k+"/cost" in measured]
        directions = [False] if any(a <= b for a, b in zip(order, order[1:])) else []
        notes = list(rule["notes"])
    elif rule.get("parse") == "ten_trial_means":
        # A resource stop: registered ten-trial means for every architecture and graph cell that finished.
        measured = {}
        for key, raw in re.findall(r"^ten trials (\S+) (\[.*\])$", content, re.M):
            scores = json.loads(raw)
            assert len(scores) == 10
            value = statistics.mean(float(v) for v in scores)
            assert measured.get(key, value) == value, key
            measured[key] = value
        tol = spec["tolerance"]
        lead = rule["direction"]["lowest"]
        directions = [False] if any(v <= measured[lead] for k, v in measured.items() if k != lead) else []
        notes = list(rule["notes"])
    elif ident=="Y1r9yCMzeA":
        measured=graph_scores(out,runs)
        tol=spec["tolerance"]
        directions=[v>measured[k[:-4]+"hard"] for k,v in measured.items()
                    if k.endswith("easy") and k[:-4]+"hard" in measured]
        notes=[spec["recovery"]]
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
    assert missing <= set(spec.get("allowed_missing", [])) | set(rule.get("missing", []))
    assert measured and all(math.isfinite(v) for v in measured.values())
    within={k:abs(v-target[k])<=tol[k] for k,v in measured.items()}
    # PROTOCOL.md: a reversed primary comparison is "not reproduced" when measurements are complete.
    if directions and not all(directions) and not missing:
        outcome="not reproduced"
    elif all(within.values()) and not missing:
        outcome="reproduced"
    elif any(within.values()) or (directions and all(directions)):
        outcome="partially reproduced"
    else:
        outcome="not reproduced"
    result=dict(id=ident,outcome=outcome,claimed=target,measured=measured,within_tolerance=within,
                directions=directions,seconds=sum(r["client_elapsed_s"] for r in runs),
                cost_estimate_usd=sum(float(r["gross_cost_estimate_usd"]) for r in runs),
                log=log.name,run_history=[r["purpose"] for r in runs],deviations=notes)
    if missing:
        result["unmeasured"] = sorted(missing)
        result["deviations"].append(rule.get("missing_reason") or spec["missing_reason"])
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
