"""Run a registered local attempt and retain its commands, outputs and measurements."""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

from frame import ROOT


def project_bytes():
    total = 0
    todo = [ROOT]
    while todo:
        try:
            entries = os.scandir(todo.pop())
        except FileNotFoundError:
            continue
        with entries:
            for entry in entries:
                try:
                    st = entry.stat(follow_symlinks=False)
                    if st.st_file_attributes & 0x400:  # Do not cross a Windows reparse point.
                        continue
                    if st.st_file_attributes & 0x10:
                        todo.append(entry.path)
                    else:
                        total += st.st_size
                except FileNotFoundError:
                    continue
    return total


def storage_ok():
    if shutil.disk_usage(ROOT).free < 15 * 1024**3:
        return False
    cache = ROOT / ".work" / "storage.json"
    command = ["powershell.exe", "-NoProfile", "-Command",
               "(Get-CimInstance Win32_PerfRawData_PerfDisk_LogicalDisk -Filter \"Name='E:'\").DiskWriteBytesPersec"]
    writes = int(subprocess.check_output(command, text=True, timeout=30).strip())
    if cache.exists():
        old = json.loads(cache.read_text())
        growth = writes - old["volume_writes"]
        if 0 <= growth and old["project_bytes"] + growth < 19_000_000_000:
            return True
    size = project_bytes()
    cache.write_text(json.dumps(dict(volume_writes=writes, project_bytes=size)))
    return size < 19_000_000_000


def metrics(log):
    fields = {"coverage": "coverage", "pi width": "pi_width", "winkler": "winkler"}
    values = {}
    for name, number in re.findall(r"Average test (coverage|pi width|winkler):\s*(-?[\d.]+(?:[eE][+-]?\d+)?)", log):
        values[fields[name]] = float(number)
    return values


def main(ident):
    assert re.fullmatch(r"[A-Za-z0-9_-]+", ident)
    recipe = ROOT / "attempts" / ident
    spec = json.loads((recipe / "registration.json").read_text(encoding="utf-8-sig"))
    with (ROOT / f"pool/draw-{spec['area']}.csv").open() as f:
        assert any(r["id"] == ident and r["role"] == "attempt" for r in csv.DictReader(f))
    assert ident in {"WGqibe5H3W", "aJ3tiX1Tu4"}, "no reviewed runner for this paper"
    out = ROOT / "results" / ident
    job = ROOT / ".work/attempts" / ident
    job.mkdir(parents=True, exist_ok=True)
    out.mkdir(exist_ok=True)
    if (out / "outcome.json").exists():
        print((out / "outcome.json").read_text())
        return
    lock = (job / "run.lock").open("x")
    start = time.monotonic()
    name = "audit-rescp-" + str(os.getpid())
    journal = out / "commands.jsonl"
    history = [json.loads(s) for s in journal.read_text().splitlines()] if journal.exists() else []
    prior_seconds = sum(row["seconds"] for row in history)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")

    def run(stage, cmd, limit=1800, cwd=job):
        index = len(list(out.glob("*.log"))) + 1
        log = out / f"{index:02d}-{stage}.log"
        record = dict(stage=stage, argv=list(map(str, cmd)), cwd=str(cwd), log=log.name,
                      utc=datetime.now(timezone.utc).isoformat())
        before = time.monotonic()
        remaining = spec["resource_seconds"] - prior_seconds - (before-start)
        if remaining <= 0 or not storage_ok():
            raise RuntimeError("resource guard before " + stage)
        timeout = min(limit, remaining)
        print(stage, log.name, flush=True)
        with log.open("xb") as stream:
            p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=stream, stderr=subprocess.STDOUT)
            reason = None
            while p.poll() is None:
                try:
                    p.wait(timeout=min(30, max(.1, timeout - (time.monotonic()-before))))
                except subprocess.TimeoutExpired:
                    if time.monotonic()-before >= timeout:
                        reason = "timeout"
                    elif not storage_ok():
                        reason = "storage"
                    if reason:
                        if cmd[:1] == ["docker"]:
                            subprocess.run(["docker","--context","desktop-linux","rm","-f",name],stdout=stream,stderr=stream)
                        if p.poll() is None:
                            subprocess.run(["taskkill","/PID",str(p.pid),"/T","/F"],stdout=stream,stderr=stream)
                        p.wait()
                        break
        record.update(exit_code=p.returncode, seconds=round(time.monotonic()-before,3), limit_s=timeout, stopped=reason)
        with journal.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record)+"\n")
        if reason == "storage":
            raise RuntimeError("storage guard stopped " + stage)
        return record, log

    image = "python@sha256:a6e34c598f2467ed0e9a8d349809fcd8b5c603269512df273a0bb1784edc11b1"
    def container(stage, command, network, limit, work="/job"):
        cmd = ["docker","--context","desktop-linux","run","--pull=never","--rm","--name",name,
               "--read-only","--cpus","4","--memory","11g","--shm-size","512m",
               "--mount", f"type=bind,source={job},target=/job",
               "--tmpfs","/tmp:rw,size=512m","--workdir",work,
               "-e","HOME=/job/home","-e","MAMBA_ROOT_PREFIX=/job/mamba","-e","PIP_NO_INPUT=1",
               "-e","PIP_NO_CACHE_DIR=1","-e","PIP_INDEX_URL=https://pypi.org/simple",
               "-e","WANDB_MODE=disabled","-e","DO_NOT_TRACK=1","-e","OMP_NUM_THREADS=4",
               "-e","OPENBLAS_NUM_THREADS=4","-e","MKL_NUM_THREADS=4","-e","HF_HOME=/job/home/hf",
               "-e","PYTHONPATH=/job/release","-e","MPLBACKEND=Agg","-e","MPLCONFIGDIR=/tmp/mpl",
               "-e","PATH=/job/git/bin:/usr/local/bin:/usr/bin:/bin"]
        if not network:
            cmd.extend(["--network","none"])
        return run(stage, cmd+[image]+command, limit)

    def require(result):
        record, log = result
        if record["exit_code"] or record["stopped"]:
            raise RuntimeError(f"{record['stage']} stopped; see {log.name}")

    try:
        require(run("hardware", ["nvidia-smi","--query-gpu=name,driver_version,memory.total,memory.free,utilization.gpu","--format=csv"]))
        release = job / "release"
        git = ["git","-c","credential.helper="]
        if not (release / ".git").exists():
            require(run("clone",git+["clone","--no-checkout","--filter=blob:none","--depth","1",spec["repo"],"release"]))
        git += ["-C",str(release)]
        if subprocess.run(git+["cat-file","-e",spec["revision"]+"^{commit}"],capture_output=True).returncode:
            require(run("fetch",git+["fetch","--depth","1","origin",spec["revision"]]))
        patterns = ["/environment.yaml","/README.md","/data/solar/","/reservoir_conformal_prediction/*.py",
                    "/reservoir_conformal_prediction/src/","/reservoir_conformal_prediction/configs/",
                    "/reservoir_conformal_prediction/logs/base/solar/rnn/2025-07-16/17-55-58/"]
        if ident == "aJ3tiX1Tu4":
            patterns = ["/README.md","/main/plot_main_result.py","/main/main_result/"]
        require(run("sparse",git+["sparse-checkout","set","--no-cone",*patterns]))
        require(run("checkout",git+["checkout","--detach",spec["revision"]]))
        assert subprocess.check_output(git+["rev-parse","HEAD"],text=True).strip() == spec["revision"]
        if ident == "aJ3tiX1Tu4":
            _, inputs = run("inputs",git+["ls-tree","-r",spec["revision"],"main/main_result"])
            assert len(inputs.read_text().splitlines()) == 60
            packages = ["numpy==1.26.4", "matplotlib==3.9.4"]
            require(container("wheels",["python","-m","pip","download","--only-binary=:all:",
                                        "--dest","/job/wheels",*packages],True,900))
            # Keep the installed environment in tmpfs. The release reads only local records.
            cmd = ["sh","-ec",'python -m pip install --no-index --find-links=/job/wheels --target=/tmp/packages "$1" "$2"; PYTHONPATH=/tmp/packages python -m pip freeze --path /tmp/packages; PYTHONPATH=/tmp/packages python "$3"',
                   "analysis",*packages,spec["argv"][0]]
            record, output = container("released-run",cmd,False,1200,"/job/release")
            require((record,output))
            scalar = re.findall(r"^(coverage gap|size reduction):([-+0-9.eE]+)\s*$",output.read_text(),re.M)
            measured = {k.replace(" ","_"):float(v) for k,v in scalar}
            assert measured.keys() == spec["published"].keys()
            within = {k:abs(v-spec["published"][k]) <= spec["tolerance"][k] for k,v in measured.items()}
            direction = measured["size_reduction"] > 0
            outcome = ("reproduced" if all(within.values()) else "partially reproduced") if direction else "not reproduced"
            result = dict(id=ident,outcome=outcome,claimed=spec["published"],measured=measured,
                          within_tolerance=within,direction_holds=direction,
                          seconds=round(prior_seconds+time.monotonic()-start,3),cost_usd=0,
                          deviations=["Reanalysis of released split results. No model retraining.",
                                      "Noninteractive Matplotlib backend; author script unchanged."],
                          phases=[json.loads(s) for s in journal.read_text().splitlines()])
            tmp = out / "outcome.tmp"
            tmp.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
            tmp.replace(out / "outcome.json")
            print(outcome,measured)
            return
        require(run("inputs",git+["ls-tree","-r",spec["revision"],"data/solar","reservoir_conformal_prediction/logs/base/solar/rnn"]))
        package = job / "micromamba.tar.bz2"
        if not package.exists() or hashlib.sha256(package.read_bytes()).hexdigest() != "9a97976244929bbae28fb1fae504e74a3e7e6d1932870e3a03321f01b7fbd07b":
            require(run("bootstrap",["curl.exe","-fLsS","--retry","2","--max-time","300","https://conda.anaconda.org/conda-forge/linux-64/micromamba-2.10.0-0.tar.bz2","-o",str(package)]))
        assert hashlib.sha256(package.read_bytes()).hexdigest() == "9a97976244929bbae28fb1fae504e74a3e7e6d1932870e3a03321f01b7fbd07b"
        with tarfile.open(package) as tar, (job/"micromamba").open("wb") as dest:
            shutil.copyfileobj(tar.extractfile("bin/micromamba"), dest)
        mamba = ["/job/micromamba","--no-rc","create","-y"]
        # The YAML includes two pip VCS dependencies, and the official slim image omits Git.
        boot, _ = container("install-git",mamba+["-p","/job/git","-c","conda-forge","git"],True,900)
        setup, _ = container("released-environment",mamba+["-p","/job/env","-f","/job/release/environment.yaml"],True,1800)
        python = "/job/env/bin/python"
        trial = None
        if not setup["exit_code"] and not setup["stopped"]:
            trial = container("released-run",[python,*spec["argv"]],False,7200,"/job/release/"+spec["cwd"])
        if trial is None or trial[0]["exit_code"] or trial[0]["stopped"]:
            (job / "recover.sh").write_bytes((recipe / "recover.sh").read_bytes().replace(b"\r\n",b"\n"))
            recovery, _ = container("runtime-environment",["sh","/job/recover.sh"],True,2400)
            if recovery["exit_code"] == 0 and not recovery["stopped"]:
                python = "/job/runtime/bin/python"
                trial = container("recovery-run",[python,*spec["argv"]],False,7200,"/job/release/"+spec["cwd"])
        measured = metrics(trial[1].read_text(encoding="utf-8",errors="replace")) if trial else {}
        published = spec["published"]["ResCP"]
        matches = {k: abs(v-published[k]) <= (.01 if k=="coverage" else abs(published[k])*.05) for k,v in measured.items()}
        # The release has no SCP runner and gives no count for the published seed aggregate.
        outcome = ("partially reproduced" if any(matches.values()) else "not reproduced") if measured else "could not run"
        if measured:
            container("versions",[python,"-m","pip","freeze"],False,120)
        result = dict(id=ident,outcome=outcome,claimed=spec["published"],measured={"ResCP":measured or None,"SCP":None},
                      within_tolerance=matches,seconds=round(prior_seconds+time.monotonic()-start,3),cost_usd=0,
                      deviations=["Linux CPU on Docker; at most four threads","sparse checkout of the pinned release",
                                  "seed 0; published aggregation count unresolved","no matched SCP release entry point"],
                      phases=[json.loads(s) for s in journal.read_text().splitlines()])
        result["deviations"] += ["runtime-only CPU environment attempted"] if any(r["stage"]=="runtime-environment" for r in result["phases"]) else []
        tmp = out / "outcome.tmp"
        tmp.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        tmp.replace(out / "outcome.json")
        print(outcome, measured)
    finally:
        lock.close()
        (job / "run.lock").unlink()


if __name__ == "__main__":
    assert metrics("Average test coverage: 0.90\nAverage test winkler: 1.23") == {"coverage":.9,"winkler":1.23}
    main(*sys.argv[1:])
