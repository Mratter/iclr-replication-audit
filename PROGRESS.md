# Audit progress

## 2026-11-27

M0 is open. The first local commit records the owner's brief. Commit `460fb6d` freezes the protocol before individual paper screening. The sampling frame uses both ICLR main-conference editions and four title-defined areas. The 2025 export contains abstracts. The 2026 export omits that field, so a 2026 repository link has to appear in the project URL or event media to qualify. Rates will describe this indexed population only.

The official exports are cached under `.work/`. To rebuild the committed frame, download `https://iclr.cc/static/virtual/data/iclr-YEAR-orals-posters.json` for 2025 and 2026 into `.work/iclr-YEAR.json`, then run `python -B scripts/frame.py` from the repository root. It checks both original SHA-256 digests. The CSV retains mechanically excluded records with their reasons. A blank frame reason means the paper entered screening.

Run `python -B scripts/check.py` to verify screening records, find the next unresolved paper per area and regenerate `results/status.json` from the pool, results directories and shared ledger. Screen in the order specified in the protocol. Keep a single review per paper in `pool/reviews.jsonl`. Screening has no effect on reproduction outcome counts.

Direct requests to the OpenReview API and PDFs returned HTTP 403 on this machine. Use the official proceedings indexes at `https://proceedings.iclr.cc/paper_files/paper/2025` and `https://proceedings.iclr.cc/paper_files/paper/2026`. Match the paper title and open its conference PDF. Open the author repository separately. Abstracts and README claims alone cannot establish a runnable comparison.

The first eligible candidate is Leave-One-Out Stable Conformal Prediction. Its Figure 1 targets and source hash are in `results/screening/loo-source.json`. Download the CSV at the recorded URL and run `python -B pool/loo_targets.py PATH_TO_CSV` to recover them. These values describe the authors' experiment. There has been no reproduction attempt. See the per-paper screening records for sources, resource estimates and outstanding checks.
