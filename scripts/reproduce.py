"""Launch a committed Modal recipe, or finish a measurement already on disk."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from adjudicate import adjudicate

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ident")
    parser.add_argument("--retry", action="store_true", help="run the committed recovery for a failed job")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.ident):
        parser.error("invalid paper identifier")
    folder = ROOT / "results" / args.ident
    outcome = folder / "outcome.json"
    if outcome.exists():
        print(outcome.read_text())
        return
    records = sorted((json.loads(p.read_text()) for p in folder.glob(args.ident + "-*.json")),
                     key=lambda r: r["requested_utc"])
    if records and any("finished_utc" not in r for r in records):
        raise SystemExit("An existing Modal launch still needs its completion journal.")
    if not records or records[-1]["exit_code"] != 0:
        if records and not args.retry:
            raise SystemExit("Inspect the failed run and commit the recovery before using --retry.")
        env = dict(os.environ, UV_CACHE_DIR="E:/Flagships/_cache/uv", HF_HOME="E:/Flagships/_cache/hf",
                   UV_OFFLINE="1", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        client = Path(env.get("LOCALAPPDATA", ".")) / "uv/cache/archive-v0/JoxGK_XUK2r27Oog"
        if (client / "Scripts/python.exe").exists():
            env.update(VIRTUAL_ENV=str(client), UV_PYTHON=str(client / "Scripts/python.exe"))
        subprocess.run(["uv", "run", "--with", "modal", "python", "-m", "modal", "run",
                        "scripts/modal_job.py", "--ident", args.ident], cwd=ROOT, env=env, check=True)
        subprocess.run([sys.executable, "-B", "scripts/billing.py"], cwd=ROOT, env=env, check=True)
    adjudicate(args.ident)


if __name__ == "__main__":
    main()
