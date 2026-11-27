"""Run one reviewed screening command within a paper's cumulative 300-second budget."""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from frame import ROOT


def main(ident, *cmd):
    with (ROOT / "pool/frame.csv").open(encoding="utf-8", newline="") as stream:
        row, = (r for r in csv.DictReader(stream) if r["id"] == ident and not r["frame_reason"])
    assert re.fullmatch(r"[A-Za-z0-9_-]+", ident)
    folder = ROOT / ".work/smoke" / ident
    folder.mkdir(parents=True, exist_ok=True)
    evidence = ROOT / "results/screening/smoke" / ident
    evidence.mkdir(parents=True, exist_ok=True)
    records = sorted(evidence.glob("*.json"))
    remaining = 300 - sum(json.loads(p.read_text())["seconds"] for p in records)
    assert remaining > 0 and shutil.disk_usage(folder).free >= 15 * 1024**3
    log = evidence / f"{len(records)+1:02d}.log"
    cwd = folder / "release"
    if cmd == ("clone",):
        cmd = ["git", "-c", "credential.helper=", "clone", "--depth", "1", row["repos"].split()[0], "release"]
        cwd = folder
    elif cmd[:1] == ("--cwd",):
        subdir, *cmd = cmd[1:]
        target = (cwd / subdir).resolve()
        assert target.is_relative_to(cwd.resolve()) and target.is_dir(), subdir
        cwd = target
    cache = folder / "cache"
    cache.mkdir(exist_ok=True)
    env = dict(os.environ, UV_CACHE_DIR=str(cache), TMP=str(cache), TEMP=str(cache),
               PIP_CACHE_DIR=str(cache), MPLCONFIGDIR=str(cache), TORCH_HOME=str(cache),
               XDG_CACHE_HOME=str(cache), HF_HOME="E:/Flagships/_cache/hf", WANDB_MODE="disabled",
               UV_PYTHON_INSTALL_DIR=str(folder / "python"), UV_PYTHON_BIN_DIR=str(folder / "bin"),
               UV_NO_CONFIG="1", GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1",
               OMP_NUM_THREADS="4", OPENBLAS_NUM_THREADS="4", MKL_NUM_THREADS="4",
               UV_CONCURRENT_DOWNLOADS="4", UV_CONCURRENT_BUILDS="1", UV_CONCURRENT_INSTALLS="4")
    start = time.monotonic()
    record = dict(command=list(cmd), cwd=str(cwd.relative_to(ROOT)), timeout_s=remaining,
                  utc=datetime.now(timezone.utc).isoformat())
    with log.open("xb") as out:
        try:
            process = subprocess.Popen(cmd, env=env, cwd=cwd, stdout=out, stderr=subprocess.STDOUT)
        except OSError as exc:
            out.write((str(exc) + "\n").encode("utf-8"))
            record["launch_error"] = type(exc).__name__
            code = 127
        else:
            try:
                code = process.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], stdout=out, stderr=out)
                code = process.wait()
                record["timed_out"] = True
    record.update(seconds=round(time.monotonic()-start, 3), exit_code=code)
    log.with_suffix(".json").write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
    print(record)
    return code


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
