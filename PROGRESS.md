# Audit progress

## Current state, 28 November 2026 (session 2, after the 28 November steer)

**Milestones.**
- M0–M3 done. M4 done: two deep dives. M5 has three drafts compiled to PDF on Modal (`paper/meta`, `paper/genbo`, `paper/graphshap`) and 20 unsent author notes in `outreach/`. M6 done: `docs/TOUR.md` covers both deep dives in full.

**Registered outcomes, at the $1 allowance, unchanged** (`results/status.json`): 4 reproduced, 14 partially reproduced, 1 not reproduced, 5 could not run, out of 24.

**Outcomes with an extended allowance**, reported beside the registered ones (`results/extended/*/outcome.json`, PROTOCOL.md amendments of 28 November):
- LinearRAG: could not run → reproduced.
- UnitSphere: partial → partial; with all 13 cells, SCHull is lowest.
- SIL: unchanged; PRC-50 and PRC-100 did not finish.
- ANaGRAM: unchanged; the L-BFGS arm did not finish a seed in 12,000 s because XLA compile times kept growing up to 51 minutes. By the protocol text it stays partial. By any complete measurement, and by the adjudicator as first written, it would be not reproduced. Both readings are in `results/extended/o1IiiNIoaA/outcome.json`.
- BTTA-DG: not attempted, because it does not fit one $1 job.

**Deep dives** (selection rule in PROTOCOL.md, written before the selection was computed):
- GenBO: eight seeds; the registered extension's H1 holds. Details in `results/deep-dives/GBWkRRJrdu/summary.json`.
- GraphSHAP-IQ: exact regeneration; the depth 5–6 extension's H1 fails. Details in `results/deep-dives/9tKC0YM8sX/summary.json`.

**Modal.** The cap was raised to $10 on 28 November by the orchestrator (AGENTS.md). `scripts/check.py` reports booked and outstanding amounts; run `scripts/billing.py` first.

**Resume commands.**
- Status: `python -B scripts/check.py`.
- Billing: `scripts/billing.py`, with `UV_CACHE_DIR=E:/Flagships/_cache/uv`, `UV_OFFLINE=1`, and `VIRTUAL_ENV`/`UV_PYTHON` pointing at the cached Modal client `%LOCALAPPDATA%/uv/cache/archive-v0/JoxGK_XUK2r27Oog`.
- Analysis and drafts: `cd scripts && uv run --no-project --with matplotlib==3.9.2 python -B analyze.py`, then `report.py`, `deep_dives.py`, `report_deep.py` and `outreach.py`.
- Compile the PDFs: `uv run --with modal python -m modal run scripts/typeset.py`, which writes `paper/*/main.pdf` and a journal under `results/typeset/`.
- Deep-dive and extended jobs: `modal run scripts/modal_job.py --ident ID --extension|--extended --stage NAME`.

## This session, in order

1. Reconciled the cut-off session's runs, then attempted every remaining paper (see git history from `583d56c`).
2. Raised the cap in `scripts/check.py` and `scripts/modal_job.py`, which reads it from `check.py`. Per-paper limits are now $1 for attempts, $1.75 for a deep dive and $1.50 for extended reruns, with at most $1 per job.
3. Deep-dive selection (`scripts/select_deep_dives.py`, `attempts/deep-dive-feasibility.json`):
   - Deep dive one: ANaGRAM and UnitSphere were skipped because their runs had been resource-stopped. GenBO was selected.
   - Deep dive two: Pyrregular was ruled out on documented compute, WR-CP by a probe (about $6 per replicate) and GraphArena because it needs proprietary APIs. GraphSHAP-IQ was selected.
4. Extended reruns, in the coordinator's order: ANaGRAM's L-BFGS arm, LinearRAG, SIL, UnitSphere. BTTA-DG skipped.
5. Compiled all drafts on Modal and fixed the overfull boxes with `xurl` and `\sloppy`.

## Errors of the audit's own, this session (all logged beside the affected run)

- This Git Bash halves backslashes inside heredocs. That broke string literals in three recipes (BTTA-DG, ANaGRAM L-BFGS, report scripts). Write escapes with the editor or `chr(10)`, never through a shell heredoc.
- Long logs lose their middle on export. GenBO's first seeds and extension runs lost most regret lines and were rerun unchanged with the lines teed to the returned stream. Seed 2 of the extension was seen before its rerun, and it matched.
- The WR-CP probe first named a non-existent script ($0.06).
- `typeset.py` imported `msvcrt` at module level, so the container failed to start. That run's journal was reconstructed from the ledger and the Modal app list.
- ANaGRAM's L-BFGS rerun (about $0.79) produced no measurement.
- SIL's extended ceilings were sized from a misread progress counter. About $1.4 bought no measurement. PRC-50 also hit Modal's sandbox limit before the inner timeout, so `modal_job.py` now catches that case and leaves a 90 s margin.

## Downloads to this PC

- Session 2 before the steer: matplotlib with numpy (about 27 MB), and a 0.9 MB probe of the MisD-CLIP Drive link.
- After the steer: pypdf 5.1.0 (about 0.3 MB) for a layout check of GenBO's Table 4, and the pinned GraphSHAP-IQ tree listing (0.66 MB). Nothing else; all heavy data stayed on Modal.

## Waiting for the owner

- Review all outcomes and both deep dives.
- GenBO: the open question is whether Table 4's VSD figure used a different variant.
- ANaGRAM: the registered outcome is partial; the extended outcome is in its file. The adjudicator's complete-measurement condition was written after its log had been read.
- Authorship and AI-disclosure wording; whether any outreach note is ever sent.

## Not verified

- No bibliography beyond the proceedings and repository URLs in the registrations.
- `attempts/codes.json` is one coder's judgement.
- PDFs were checked through the LaTeX log only (overfull boxes, warnings); nobody has looked at them page by page.

## Dead ends already tried

- OpenReview returns 403; use proceedings.iclr.cc.
- MisD-CLIP DTD: Drive needs a sign-in, ELEVATER's host is gone.
- TimeSeg: Dataverse returns 403.
- GraphArena: score one task at a time, or memory runs out.
- UnitSphere: `requirements.txt` points pip at data.dgl.ai, which fails TLS on Modal.
- LinearRAG: GPU spaCy through CuPy left torch with no CUDA device. Four CPU threads work.
- SIL: PRC-50 and PRC-100 need hours of T4.
