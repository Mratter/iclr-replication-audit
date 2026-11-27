"""Append provider charges for completed apps and retain a local audit-only billing export."""
import csv
import json
import os
import subprocess
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from pathlib import Path

from check import LEDGER, ROOT, costs


def main():
    jobs = {}
    for f in (ROOT/"results").rglob("*.json"):
        r=json.loads(f.read_text(encoding="utf-8-sig"))
        if isinstance(r,dict) and r.get("app_id") and r.get("finished_utc"):
            jobs[r["app_id"]]=r
    if not jobs:
        return
    date=min(job["requested_utc"][:10] for job in jobs.values())
    cmd=["uv","run","--with","modal","python","-m","modal","billing","report","--start",date,"--end",(datetime.now(timezone.utc).date()+timedelta(days=1)).isoformat(),"--json"]
    data=json.loads(subprocess.check_output(cmd,encoding="utf-8"))
    charges={r["object_id"]:Decimal(0) for r in data if r["object_id"] in jobs}
    # A stopped image build that never created a sandbox can have no usage rows.
    # Keep polling the same app on later reconciliations for delayed build charges.
    for appid, job in jobs.items():
        if job.get("provisioning_failure") and job.get("provider_state", {}).get("state") == "stopped" and not job.get("sandbox_id"):
            charges.setdefault(appid, Decimal(0))
    evidence=[]
    for row in data:
        if row["object_id"] in jobs:
            charges[row["object_id"]]+=Decimal(str(row["cost"]))
            evidence.append(row)
    when=datetime.now(timezone.utc).isoformat()
    import msvcrt
    with (ROOT/".work/audit-ledger.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_LOCK,1)
        with LEDGER.open(encoding="utf-8-sig",newline="") as f:
            rows=[r for r in csv.DictReader(f) if r["project"].strip().lower()=="audit"]
        latest={r["purpose"]:r for r in rows}
        for appid,value in charges.items():
            job=jobs[appid]
            prior=latest[job["purpose"]]
            if prior["status"]=="reconciled" and Decimal(prior["usd_estimate"])==value:
                continue
            if prior["status"]=="reserved" and value==0 and not job.get("provisioning_failure"):
                continue
            row=dict(prior,date=when,seconds=round(job["client_elapsed_s"]),usd_estimate=str(value),
                     status="actual" if prior["status"]=="reserved" else "reconciled")
            rows.append(row)
            costs(rows)
            with LEDGER.open("a",encoding="utf-8",newline="") as f:
                csv.DictWriter(f,fieldnames=prior.keys()).writerow(row)
    (ROOT/"results/billing.json").write_text(json.dumps(dict(checked_utc=when,rows=evidence),indent=2)+"\n")
    print("Provider charges",sum(charges.values()),"USD for",len(charges),"completed apps")


if __name__=="__main__":
    main()
