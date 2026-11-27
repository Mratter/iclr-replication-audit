"""Build pool/frame.csv from the two frozen, unmodified ICLR program exports in .work/."""
import csv
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    2025: "ebd6fa23d9ca54628eb715885756bf7e5addf72db134648dc683251678f86a70",
    2026: "064c43404a720a56ae51831dd6db48bfb58ec79f300f29b8d7cc8f889fcf1aca",
}
AREAS = {
    "uncertainty": r"conformals?|calibrations?|uncertaint(?:y|ies)",
    "structured": r"tabulars?|time\s+series|forecastings?",
    "graph": r"graphs?|clusterings?",
    "statistical": r"bandits?|kernels?|bayesians?|optimizations?|gradients?",
}
REPO = re.compile(r"(?<![\w./-])(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+)", re.I)


def rank(stage, row):
    key = f"{stage}|20261127|{row['year']}|{row['id']}"
    return hashlib.sha256(key.encode()).hexdigest(), row["year"], row["id"]


def build():
    rows = {}
    for year, digest in SOURCES.items():
        raw = (ROOT / f".work/iclr-{year}.json").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digest, f"{year} export changed"
        program = json.loads(raw)
        assert program["count"] == len(program["results"]) and not program["next"]
        for event in program["results"]:
            title = event["name"]
            accepted = event["sourceurl"] == f"https://openreview.net/group?id=ICLR.cc/{year}/Conference" and event["decision"].startswith("Accept")
            forum = parse_qs(urlsplit(event["paper_url"] or "").query).get("id", [""])[0]
            if accepted:
                assert forum
            ident = forum if accepted else f"event-{event['id']}"
            normalized = re.sub(r"[-‐‑‒–—]", " ", title.casefold())
            area = next((a for a, words in AREAS.items() if re.search(rf"\b(?:{words})\b", normalized)), "")
            fields = [event["url"], event.get("abstract"), *(m.get("uri") for m in event["eventmedia"])]
            links = []
            for owner, name in REPO.findall(" ".join(filter(None, fields))):
                name = name.rstrip(".").removesuffix(".git")
                if name and owner.lower() not in {"orgs", "topics", "features", "marketplace", "settings"}:
                    url = f"https://github.com/{owner}/{name}"
                    if url not in links:
                        links.append(url)
            reason = ""
            if not accepted:
                reason = "outside main conference"
            elif not area:
                reason = "outside title areas"
            elif not links:
                reason = "no indexed repository link"
            row = dict(year=year, id=ident, title=title, area=area, program=f"https://iclr.cc{event['virtualsite_url']}",
                       paper=event["paper_url"] or "", repos=" ".join(links), frame_reason=reason)
            key = year, ident
            if key in rows:
                assert all(rows[key][k] == row[k] for k in row if k != "program"), key
            else:
                rows[key] = row
    path = ROOT / "pool/frame.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=next(iter(rows.values())).keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows[key] for key in sorted(rows))


if __name__ == "__main__":
    build()
