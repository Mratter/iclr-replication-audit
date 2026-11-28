"""Run a committed recipe inside a time-limited Modal CPU sandbox."""
import csv
import datetime as dt
import json
import math
import os
import shlex
import shutil
import subprocess
import time
import uuid
from decimal import Decimal
from pathlib import Path

import modal
import re

ROOT = Path(__file__).resolve().parents[1]
LEDGER = Path("E:/Flagships/_orchestrator/modal-ledger.csv")
app = modal.App("replication-audit")
D = Decimal
# Non-preemptible Sandbox CPU and GiB prices, https://modal.com/pricing
CPU = D("0.00003942")
MEM = D("0.00000667")
T4 = D("0.000164")
# One project cap, read from the status checker so the two cannot drift apart.
CAP = D(re.search(r'MODAL_CAP = Decimal\("([0-9.]+)"\)', (ROOT/"scripts/check.py").read_text()).group(1))
# Per-paper limits by study type: registered attempt, deep dive, extended-allowance rerun.
LIMITS = {"attempt": D("1"), "extension": D("1.75"), "extended": D("1.5")}


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def study(purpose, ident):
    rest = purpose[len(ident)+1:]
    if re.fullmatch(r"[0-9a-f]{10}", rest):
        return "attempt"
    return rest.split("-", 1)[0]


def ledger_entry(purpose, ident, seconds, amount, state, gpu, kind="attempt"):
    with LEDGER.open("r", encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["project"].strip().lower() == "audit"]
    active = {}
    for r in rows:
        active[r["purpose"]] = D(r["usd_estimate"])
    if state == "reserved":
        if sum(active.values()) + amount > CAP:
            raise RuntimeError("Project budget exhausted")
        mine = sum(v for k,v in active.items() if k.startswith(ident+"-") and study(k, ident) == kind)
        if mine + amount > LIMITS[kind]:
            raise RuntimeError("Paper budget exhausted for "+kind)
    with LEDGER.open("a", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow([stamp(), "audit", purpose, gpu or "CPU", seconds, str(amount), state])


@app.local_entrypoint()
def main(ident: str, extension: bool = False, extended: bool = False, stage: str = ""):
    assert not (extension and extended)
    kind = "extension" if extension else "extended" if extended else "attempt"
    root = ROOT / {"extension": "extensions", "extended": "extended", "attempt": "attempts"}[kind]
    if not re.fullmatch(r"[A-Za-z0-9_]*", stage) or (stage and kind == "attempt"):
        raise ValueError(stage)
    recipe = root / ident / stage if stage else root / ident
    if recipe.parent != (root / ident if stage else root):
        raise ValueError(ident)
    files = [recipe / "cloud.json", recipe / "cloud.sh"]
    spec = json.loads(files[0].read_text())
    assert spec["kind"] in (kind, "smoke"), (spec["kind"], kind)
    if spec["kind"] in ("attempt", "extension", "extended"):
        files.append(recipe / "registration.json")
        reg = json.loads(files[-1].read_text(encoding="utf-8-sig"))
        if extension:
            choice = ROOT / "results/meta/deep-dive-selection.json"
            files.append(choice)
            chosen = json.loads(choice.read_text())
            assert spec["kind"] == "extension"
            assert ident in chosen["selected"] or (ident in chosen.get("probes", []) and stage in chosen.get("probe_stages", {}).get(ident, ["probe"]))
        if (ROOT/"pool/draw.csv").exists():
            from scripts.selection import active_draw
            assert any(r["id"] == ident for r in active_draw(ROOT))
        else:
            with (ROOT/("pool/draw-"+reg["area"]+".csv")).open() as f:
                assert any(r["id"]==ident and r["role"]=="attempt" for r in csv.DictReader(f))
    for f in files:
        subprocess.run(["git","ls-files","--error-unmatch","--",str(f)], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git","diff","--quiet","HEAD","--",str(f)], cwd=ROOT, check=True)
    if shutil.disk_usage(ROOT).free < 15 * 1024**3:
        raise RuntimeError("E: has less than 15 GiB free")
    sec, cores, gib = spec["seconds"], spec["cores"], spec["gib"]
    assert 0 < sec <= 14400 and 0 < cores <= 4 and 0 < gib <= 16
    gpu = spec.get("gpu")
    assert gpu in (None, "T4")
    rate = D(str(cores))*CPU + D(str(gib))*MEM + (T4 if gpu else 0)
    # Allow 60s for startup and a cent for log and request egress.
    bound = ((sec+60)*rate + D(".01")).quantize(D(".01"), rounding="ROUND_UP")
    label = "" if kind == "attempt" else kind+"-"+(stage+"-" if stage else "")
    purpose = ident+"-"+label+uuid.uuid4().hex[:10]
    out = ROOT / "results"
    if spec["kind"] == "smoke":
        out = out / "screening" / "smoke"
    elif kind == "extension":
        out = out / "deep-dives"
    elif kind == "extended":
        out = out / "extended"
    out = out / ident / stage if stage else out / ident
    out.mkdir(parents=True, exist_ok=True)
    if (out/"outcome.json").exists():
        raise RuntimeError("Attempt already adjudicated")
    script = files[1].read_text(encoding="utf-8")
    setup = """set -eu
mkdir -p /job/home /job/tmp
cd /job
export HOME=/job/home TMPDIR=/job/tmp HF_HOME=/job/home/hf MPLCONFIGDIR=/job/home/mpl MPLBACKEND=Agg
export WANDB_MODE=disabled GIT_TERMINAL_PROMPT=0 GIT_LFS_SKIP_SMUDGE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PIP_DISABLE_PIP_VERSION_CHECK=1
date -u; uname -a; python --version
"""
    # Keep author output in the sandbox, and bound the bytes returned here.
    export_log = """import os, sys
with open('/tmp/audit.log','rb') as stream:
    size=os.fstat(stream.fileno()).st_size
    print('raw_log_bytes='+str(size),flush=True)
    if size<=393216:
        chunks=[stream.read()]
    else:
        head=stream.read(131072)
        stream.seek(-262144,2)
        chunks=[head,b'\\n[middle omitted]\\n',stream.read()]
    for chunk in chunks:
        sys.stdout.buffer.write(chunk.decode('utf-8','replace').encode('utf-8'))
"""
    command = (f"exec 3>&1; date +%s.%N; timeout -k 2 {sec-90}s bash -exc" + shlex.quote(setup+script)
               + " > /tmp/audit.log 2>&1; rc=$?; python -c " + shlex.quote(export_log)
               + '; date +%s.%N; exit "$rc"')
    record = dict(app_id=app.app_id, id=ident, purpose=purpose, requested_utc=stamp(), seconds_limit=sec,
                  cores=cores, gib=gib, bound_usd=str(bound), unit_rate_usd_s=str(rate))
    journal = out/(purpose+".json")
    def save():
        journal.write_text(json.dumps(record,indent=2)+"\n")
    # Serial accounting on this machine, including concurrent launchers.
    import msvcrt
    with (ROOT/".work"/"audit-ledger.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_LOCK,1)
        ledger_entry(purpose,ident,sec,bound,"reserved",gpu,kind if spec["kind"]!="smoke" else "attempt")
    save()
    start = time.monotonic()
    box = modal.Sandbox.create("bash","-c",command, app=app,
             image=modal.Image.from_registry(spec.get("image", "python:3.11-bookworm")),
             timeout=sec, gpu=gpu, cpu=(cores,cores), memory=(gib*1024,gib*1024))
    record["sandbox_id"] = box.object_id
    save()
    box.wait(raise_on_termination=False)
    wall = time.monotonic()-start
    try:
        stdout, stderr = box.stdout.read(), box.stderr.read()
        code = box.returncode
    except Exception as exc:
        # Modal's own sandbox timeout can fire before the inner timeout; nothing can be read back then.
        stdout, stderr, code = "", "sandbox output unavailable: " + repr(exc)[:500], -1
        record["sandbox_timeout"] = True
    (out/(purpose+".log")).write_text(stdout+"\n"+stderr,encoding="utf-8")
    record.update(exit_code=code, client_elapsed_s=wall, finished_utc=stamp())
    # Client wall time includes provisioning. This is a gross compute estimate.
    # Use the full reservation if provisioning outlasts the startup allowance.
    actual = min(bound, (D(math.ceil(wall))*rate+D(".00002")).quantize(D(".000001"),rounding="ROUND_UP"))
    record["gross_cost_estimate_usd"] = str(actual)
    save()
    # billing.py appends the provider amount. Keep the reservation until that row arrives.
    print(purpose, "exit",code, "seconds",round(wall,2), "estimated USD",actual)
