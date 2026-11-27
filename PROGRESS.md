# Audit progress

## Current state, 27 November 2026

M0 is complete. The 170 reviewed candidates yielded 32 eligible papers. The frozen draw has 24 selections and eight reserves. M1 and M2 are in progress. Run a registered paper with `python -B scripts/reproduce.py PAPER_ID`. It checks for a saved outcome or a live submission before starting a Modal job. Cloud code, packages and scientific input data stay in the sandbox.

Fifteen papers have adjudicated outcomes: three reproduced, ten partially reproduced, one not reproduced and one could not run. The three full matches reconstruct statistics from released records (WR-CP, GraphSHAP-IQ and Pyrregular). RRNCO completed nine routing cost comparisons, without the matching gaps. PNTrain improved on its ablation for holidays and ordinary days, but its release provided no STAEformer comparator. Other diagnostics and measured scores are in each paper's result folder.

SAGE's published 4096-dimensional SPED evaluation needs a PCA transform that is missing from the public artifacts. Fitting it requires the separately gated MSLS training inputs. The original draw remains in place. Before execution we activated graph reserve MCbiF under the protocol's eligibility correction rule. The symbolic-regression screening entry also mistook a ground-truth benchmark archive for the 77 black-box problems in Figure 5. The first statistical reserve is now active. Details and source URLs for both pre-execution corrections are in pool/replacements.jsonl.

The owner's latest bandwidth update supersedes the dated allowance below. Reuse cached files, put heavy inputs on Modal, and return scores or short logs. Only necessary local transfers are permitted. Think twice over 500 MB and list anything over 2 GB under **Waiting for the owner**. The 15 GB of remaining bandwidth is shared across the owner's activities. This session retrieved no individual file over 20 MB to the PC.

The status checker tracks booked charges and outstanding reservations separately. At the 23:01 UTC check, Modal had reported $1.57570210 and $1.14 was reserved. Run `scripts/billing.py` with the cached client environment, then `scripts/check.py` for current figures. Next, adjudicate the running studies, work through remaining draw registrations using the released sources, and build the outcome analysis after the attempts.

The first Solar study’s temporary local environment remains in `.work/attempts/WGqibe5H3W`. The repository verifies its committed results. Automatic execution review blocked a scoped PowerShell recursive cleanup despite verifying its absolute location. At the time of the check drive E had 38.46 GiB free. All newer runs use disposable remote containers.

## Historical session notes

## 2026-11-27

M0 is open. The first local commit records the owner's brief. Commit `460fb6d` freezes the protocol before individual paper screening. The sampling frame uses both ICLR main-conference editions and four title-defined areas. The 2025 export contains abstracts. The 2026 export omits that field, so a 2026 repository link has to appear in the project URL or event media to qualify. Rates will describe this indexed population only.

The official exports are cached under `.work/`. To rebuild the committed frame, download `https://iclr.cc/static/virtual/data/iclr-YEAR-orals-posters.json` for 2025 and 2026 into `.work/iclr-YEAR.json`, then run `python -B scripts/frame.py` from the repository root. It checks both original SHA-256 digests. The CSV retains mechanically excluded records with their reasons. A blank frame reason means the paper entered screening.

Run `python -B scripts/check.py` to verify screening records, find the next unresolved paper per area and regenerate `results/status.json` from the pool, results directories and shared ledger. Screen in the order specified in the protocol. Keep a single review per paper in `pool/reviews.jsonl`. Screening has no effect on reproduction outcome counts.

Direct requests to the OpenReview API and PDFs returned HTTP 403 on this machine. Use the official proceedings indexes at `https://proceedings.iclr.cc/paper_files/paper/2025` and `https://proceedings.iclr.cc/paper_files/paper/2026`. Match the paper title and open its conference PDF. Open the author repository separately. Abstracts and README claims alone cannot establish a runnable comparison.

The first eligible candidate is Leave-One-Out Stable Conformal Prediction. Its Figure 1 targets and source hash are in `results/screening/loo-source.json`. Download the CSV at the recorded URL and run `python -B pool/loo_targets.py PATH_TO_CSV` to recover them. These values describe the authors' experiment. There has been no reproduction attempt. See the per-paper screening records for sources, resource estimates and outstanding checks.

### Session checkpoint

The frame contains 9,730 distinct program records. Of the 441 candidates that passed the metadata filters, 38 have paper-level reviews. Two meet the eligibility criteria, ten have documented exclusions, and 26 need more evidence. The remaining 403 have yet to be screened. All four areas are open. The second eligible candidate, MixLinear, has public ETTh1 inputs and a released SparseTSF baseline for the four forecast horizons. Eligibility estimates for both papers await measurement if drawn.

FlashRNN's Figure 2 identifies the H100 forward benchmark behind the speed claim. The paper describes warmups and repetitions in iterations, while the released benchmark passes those settings to a Triton function that takes milliseconds. The official Linux build matching the authors' environment requires Triton 3.0.0. Compilation and tuning costs remain open. CPiRi's Table 1 has six columns for a claim about five datasets. Its five traffic datasets fit the count, but the text does not establish the denominator. For Conformal Fairness, the official supplement contains the RAPS implementation. Its ACSIncome trial files have no RAPS-labeled CSV. The supplement hash and paths are in the screening review.

No paper code has run. The attempt counts are 0 reproduced, 0 partially reproduced, 0 not reproduced and 0 could not run. The shared ledger shows $0.00 spent and $0.00 reserved against the revised $5 cap. Outcome rates are undefined until an attempt finishes. The frame rebuilt from both pinned venue exports and the Figure 1 source targets regenerated from the authors' CSV.

### Next three steps

1. Revisit the first unresolved review in each area. For Conformal Fairness, match the RAPS parameters and author outputs to Figure 1. For CPiRi, verify which benchmarks the headline counts. For CorreGen, check the Scene15 mismatch permutations and five-seed workload against ROLL. For FlashRNN, bound the H100 run using both the released and described timing procedures.
2. Continue screening in seeded order. Freeze the draw and ordered reserves when each area has eight eligible papers or its queue is exhausted. Record any shortfall.
3. Once the draw is frozen, move to M1 and build the first selected paper's isolated one-command reproduction. Commit its target and command before executing the release.

### Continued screening, 27 November

The owner set a three-minute active review and a bounded smoke test for execution questions. The amendment preceded the first smoke test. A second amendment handles duplicate oral entries in the program. There are 67 reviews, with six eligible, 50 excluded and 11 pending. No draw or reproduction has started. Eight repositories have screening command logs. For COMPASS, a wheel-cache write failed, and a retry exhausted the setup time. The ledger shows zero spent or reserved. Next, resolve the open eligibility tests, complete the seeded strata and freeze the draw, then register and execute the first selected claim.

At 103 reviews the checker reports 14 eligible, 78 excluded and 11 pending. In uncertainty, all 42 candidates have a screening record and three early execution questions still affect which eight can enter the draw. The graph and structured-data setup checks and the statistical screening queue are in progress. The checker now compares a frozen draw to the recomputed draw before allowing later verification to proceed. No attempt has started and Modal use is still zero.

The uncertainty draw is frozen. All 42 uncertainty papers were screened, with eight eligible and 34 excluded. ResCP is first. The registered scheduling amendment lets its isolated reproduction proceed while the three other areas finish. At this point the checker reports 116 reviews, 17 eligible, 92 excluded, seven pending, and zero reproduction outcomes or cloud charges.

The first runner spent 694.819 seconds counting old smoke-test files before reaching the environment. I stopped that preflight and recorded it in the attempt journal. A separate inventory counted 4,726,823,165 bytes. Further guards reuse the inventory while charging every intervening byte written to volume E against the available margin, and re-scan when the margin is low. The registered Table 1 values came from the correct ResCP PDF; I corrected its URL in the registration before setup or execution.
### Modal execution and frozen draw

The owner moved all new setup, datasets and paper execution to Modal to protect the metered connection. The newer local allowance is 300 MB total and 100 MB for any single download. This session reused the cached Modal client and existing paper texts. No local paper environment or dataset was downloaded.

The checker froze six selections and two ordered reserves in each of four areas. The full order is in `pool/draw.csv`. Six pending eligibility decisions now have separate cloud smoke logs. WR-CP reproduced the two headline aggregates on the authors' saved split records. The first ResCP sandbox returned exit 137 with no metric and insufficient stage output. A second sandbox has a larger memory limit, a shorter environment solve, and stage markers. The one-command recipes, bounded compute and individual labels are in `attempts/`. Use the shared cache settings and the registered Modal runner. The local Docker runner records historical work only.

For this Windows host the previously installed client lives at `%LOCALAPPDATA%/uv/cache/archive-v0/JoxGK_XUK2r27Oog/Scripts/python.exe`. Set `UV_PYTHON` to that interpreter, `VIRTUAL_ENV` to its environment, `UV_OFFLINE=1`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1`, `UV_CACHE_DIR=E:/Flagships/_cache/uv` and `HF_HOME=E:/Flagships/_cache/hf`. Invoke `uv run --with modal python -m modal run scripts/modal_job.py --ident PAPER_ID`. Every cloud job has its own pre-launch ledger reservation.
