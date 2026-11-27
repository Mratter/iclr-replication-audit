"""Rebuild the Figure 1 source targets. Input is the authors' CSV, never a rerun."""
import csv
import hashlib
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

path = Path(sys.argv[1])
digest = hashlib.sha256(path.read_bytes()).hexdigest()
assert digest == "d8d70a5e873c1bebd64d926a440ec1e30e50599614ebbcaf7cb5035fa4491181"
groups = defaultdict(list)
with path.open(encoding="utf-8", newline="") as stream:
    for row in csv.DictReader(stream):
        groups[row["DGP"], row["Algorithm"], row["Method"]].append(row)
assert len(groups) == 20 and all(len(rows) == 100 for rows in groups.values())
targets = {}
paired_seconds = 0
for (dgp, algorithm, method), rows in sorted(groups.items()):
    if method in {"RO-StabCP", "LOO-StabCP"}:
        targets[f"{dgp}/{algorithm}/{method}"] = 10 ** statistics.median(float(r["LogTime"]) for r in rows)
        paired_seconds += sum(float(r["Time"]) for r in rows)

print(json.dumps(dict(source="https://raw.githubusercontent.com/KiljaeL/LOO-StabCP/3b376827c77369dd3079c14734c6282c16901890/result/results_synthetic.csv",
                      sha256=digest, statistic="Figure 1 median log10(seconds), back-transformed to seconds",
                      published_seconds=targets, published_pair_total_seconds=paired_seconds,
                      published_suite_total_seconds=sum(float(r["Time"]) for g in groups.values() for r in g)),
                 indent=2))
