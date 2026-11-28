"""Compile the LaTeX drafts under paper/ in a Modal CPU container; bring back only PDFs and log lines.

Run: uv run --with modal python -m modal run scripts/typeset.py
Each draft folder (paper/meta, paper/genbo, paper/graphshap) holds a main.tex and its inputs.
A reserved ledger row is written before the call; scripts/billing.py appends the provider charge.
"""
import csv
import datetime as dt
import hashlib
import json
import time
import uuid
from decimal import Decimal as D
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
LEDGER = Path("E:/Flagships/_orchestrator/modal-ledger.csv")
DRAFTS = ["meta", "genbo", "graphshap"]
app = modal.App("replication-audit-typeset")
image = modal.Image.debian_slim(python_version="3.11").apt_install(
    "texlive-latex-recommended", "texlive-latex-extra", "texlive-fonts-recommended", "lmodern", "cm-super-minimal")
SECONDS, CORES, GIB = 900, 1, 2


@app.function(image=image, cpu=(CORES, CORES), memory=(GIB * 1024, GIB * 1024), timeout=SECONDS, retries=0, max_containers=1)
def compile_all(bundles):
    import subprocess
    import tempfile
    out = {}
    for name, files in bundles.items():
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel, content in files.items():
                (root / rel).write_bytes(content)
            ok = True
            for _ in range(2):
                p = subprocess.run(["pdflatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode", "main.tex"],
                                   cwd=root, capture_output=True, timeout=120)
                if p.returncode:
                    ok = False
                    break
            log = (root / "main.log").read_text(errors="replace") if (root / "main.log").exists() else p.stdout.decode(errors="replace")
            keep = [l for l in log.splitlines() if l.startswith(("This is pdfTeX", "Output written", "Overfull", "Underfull", "LaTeX Warning", "! ", "l."))]
            out[name] = dict(ok=ok, pdf=(root / "main.pdf").read_bytes() if ok else None, log=keep,
                             tail=None if ok else p.stdout.decode(errors="replace")[-3000:])
    return out


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


@app.local_entrypoint()
def main():
    import msvcrt  # Windows-only; never imported inside the container
    bundles = {}
    for name in DRAFTS:
        folder = ROOT / "paper" / name
        files = {p.name: p.read_bytes() for p in folder.iterdir() if p.suffix in (".tex", ".pdf", ".bib") and p.name != "main.pdf"}
        bundles[name] = files
    rate = D(CORES) * D("0.00003942") + D(GIB) * D("0.00000667")
    bound = ((SECONDS + 300) * rate + D(".01")).quantize(D(".01"), rounding="ROUND_UP")
    purpose = "typeset-" + uuid.uuid4().hex[:10]
    with (ROOT / ".work/audit-ledger.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        with LEDGER.open(encoding="utf-8-sig", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["project"].strip().lower() == "audit"]
        latest = {r["purpose"]: D(r["usd_estimate"]) for r in rows}
        assert sum(latest.values()) + bound <= D("10"), "project cap"
        with LEDGER.open("a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([stamp(), "audit", purpose, "CPU", SECONDS, str(bound), "reserved"])
    out = ROOT / "results/typeset"
    out.mkdir(parents=True, exist_ok=True)
    record = dict(app_id=app.app_id, id="typeset", purpose=purpose, requested_utc=stamp(), seconds_limit=SECONDS, bound_usd=str(bound))
    start = time.monotonic()
    result = {}
    try:
        result = compile_all.remote(bundles)
        record["exit_code"] = 0
    except BaseException as exc:  # keep the journal so billing can reconcile
        record["exit_code"], record["error"] = 1, repr(exc)[:2000]
    finally:
        record.setdefault("exit_code", 1)
        (out / (purpose + ".json")).write_text(json.dumps(record, indent=2) + chr(10))
    record.update(client_elapsed_s=time.monotonic() - start, finished_utc=stamp(),
                  gross_cost_estimate_usd=str(min(bound, (D(int(time.monotonic() - start) + 1) * rate).quantize(D(".000001")))))
    summary = {}
    for name, r in result.items():
        if r["pdf"]:
            (ROOT / "paper" / name / "main.pdf").write_bytes(r["pdf"])
        summary[name] = dict(ok=r["ok"], log=r["log"], tail=r["tail"], pdf_sha256=hashlib.sha256(r["pdf"]).hexdigest() if r["pdf"] else None,
                             source_sha256={k: hashlib.sha256(v).hexdigest() for k, v in bundles[name].items()})
    record["drafts"] = summary
    (out / (purpose + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    (out / (purpose + ".log")).write_text("\n".join(f"[{n}] {l}" for n, s in summary.items() for l in s["log"]) + "\n")
    for name, s in summary.items():
        print(name, "ok" if s["ok"] else "FAILED", sum(l.startswith("Overfull") for l in s["log"]), "overfull")
        if s["tail"]:
            print(s["tail"][-1500:])
