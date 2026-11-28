# Audit progress

## Current state, 28 November 2026 (session 2)

**Milestone.** M2 is complete and M3 is drafted. All 24 papers in the active draw have an adjudicated outcome. The draw is the 24 frozen selections, with the first graph and statistical reserves activated before execution (`pool/replacements.jsonl`). No other reserve was eligible to enter, because the protocol keeps runtime failures in the denominator. M4 (deep dives) was not done. M5 has a meta-report draft and author-note drafts. M6 (`docs/TOUR.md`) is written.

**Outcomes** (`results/status.json`, `results/meta/rates.csv`): 4 reproduced, 14 partially reproduced, 1 not reproduced, 5 could not run. Wilson 95% intervals over 24 papers: reproduced 7–36%, partial 39–76%, not reproduced 1–20%, could not run 9–40%. No paper is unstarted or unfinished.

**Modal.** $4.7217 booked for this project, $0 outstanding, against the $5 cap. This includes screening smoke tests; the 24 attempts account for $4.61. The remaining ~$0.28 cannot fund another attempt-sized job. Stop using Modal for this project.

**Resume commands.** Run `python -B scripts/check.py` to verify records and write status. To reconcile charges, run `python -B scripts/billing.py` with `UV_CACHE_DIR=E:/Flagships/_cache/uv UV_OFFLINE=1 PYTHONUTF8=1`, and with `VIRTUAL_ENV`/`UV_PYTHON` pointing at the cached Modal client `%LOCALAPPDATA%/uv/cache/archive-v0/JoxGK_XUK2r27Oog` (`scripts/reproduce.py` sets these itself). Then `cd scripts && uv run --no-project --with matplotlib==3.9.2 python -B analyze.py && python -B report.py && python -B outreach.py` regenerates `results/meta/*`, `paper/meta/{numbers,rates,attempts,predictors}.tex` and `outreach/*.md`. `python -B scripts/reproduce.py ID` prints a saved outcome.

## What this session did

- Reconciled billing for the runs left from session 1. One ANaGRAM job had kept running after the cut-off and billed $0.85. Adjudicated MCbiF (partial), ANaGRAM (partial) and MisD-CLIP (could not run: the FRAMED Drive bundle now needs a sign-in, and the ELEVATER host no longer resolves).
- Ran the committed recoveries in protocol order: GraphArena (reproduced), SIL (partial), LinearRAG (could not run), BTTA-DG (could not run, budget stop) and UnitSphere (partial).
- Adjudicator change, made before the affected papers were scored. Following PROTOCOL.md's text, a reversed direction gives "not reproduced" only when measurements are complete. This changed no earlier outcome. Partial-result parsers now handle resource-stopped runs (`stopping.json` with `partial_metrics`).
- Stopping rules for ANaGRAM, SIL, UnitSphere, LinearRAG, BTTA-DG and MisD-CLIP were written after reading logs of runs that had already stopped. They change no target, tolerance or aggregation, and each says so.
- Audit-side errors, logged in the registrations: BTTA-DG's epoch timer collided with a released local named `len`, and a broken patch literal cost $0.013. The UnitSphere recipe had omitted notebook cell 6.
- Added Wilson intervals and `attempts/codes.json` with its predictor table (`results/meta/predictors.csv`), plus `scripts/report.py`, `scripts/outreach.py`, `paper/meta/main.tex`, `outreach/` (20 unsent drafts) and `docs/TOUR.md`.

## Downloads to this PC (over 20 MB, or otherwise notable)

- matplotlib 3.9.2 with numpy and four small dependencies, about 27 MB, into the shared uv cache. The outcome figure could not be redrawn without it, and no copy was cached.
- Two capped probes of the MisD-CLIP Drive link (about 0.9 MB of HTML) and a DNS lookup, to confirm the data is inaccessible before recording "could not run".

## Not done, and why

- **Deep dives (M4).** The budget was gone after the attempts. `results/meta/comparisons.csv` holds the discrepancy-to-tolerance ratios that the protocol's selection rule needs.
- **LaTeX not compiled.** No TeX installation on this PC. `paper/meta/main.tex` inputs generated files only.
- **Citations.** The draft cites only the proceedings and repository URLs in each registration. No bibliography has been assembled.

## Waiting for the owner

- Review every outcome before anything leaves the machine. Close calls: ANaGRAM is partial although its headline ordering reversed against ENGD, because L-BFGS is unmeasured. BTTA-DG and LinearRAG stopped for budget or configuration reasons, not author defects.
- Decide whether to fund the compute-limited papers further (local GPU or more Modal): BTTA-DG, LinearRAG (enable spaCy GPU), SIL PRC-50/100, ANaGRAM L-BFGS, UnitSphere ComENet.
- Authorship and the AI-assistance statement (`paper/VENUE.md`). Whether any `outreach/` note is sent.

## Next three steps

1. Owner review of `docs/TOUR.md` and the five could-not-run cases.
2. If budget is added, run the deep-dive selection rule over `results/meta/comparisons.csv`, then register the extensions.
3. Compile `paper/meta/main.tex` on a machine with TeX and add a verified bibliography.

## Dead ends already tried

- OpenReview API and PDFs return HTTP 403 from this machine; use proceedings.iclr.cc.
- MisD-CLIP DTD: Drive needs a sign-in, the ELEVATER blob host is gone, and the Oxford DTD splits differ from the registered ones.
- TimeSeg: Harvard Dataverse returns 403.
- GraphArena scoring with two or three workers dies of memory pressure; score one task at a time.
- UnitSphere's `requirements.txt` points pip at data.dgl.ai, which failed TLS in Modal, so the fallback install path is used.

## Historical notes

Session 1 notes (screening, draw freeze, first 16 adjudications) are in git history before commit `583d56c`.
