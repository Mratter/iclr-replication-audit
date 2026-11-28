# Tour of the replication audit

This is a guide for the owner, who has to be able to explain every part of the audit. Counts quoted here come from `results/status.json` and `results/meta/*.csv`. Run `python -B scripts/check.py` and the analysis (`cd scripts && uv run --no-project --with matplotlib==3.9.2 python -B analyze.py`, then `python -B report.py`) to regenerate them.

## 1. What the audit asks

Of the ICLR 2025 and 2026 papers that advertise code, how often does rerunning the released code on modest compute give back the paper's headline number? The audit answers this for one seeded sample of 24 papers. It does not estimate a rate for machine learning in general, for ICLR as a whole, or for papers without a repository link in the program.

## 2. The protocol, step by step (`PROTOCOL.md`)

1. **Frame.** Both official ICLR program exports, one row per paper and year (9,730 rows). Mechanical filters keep main-conference papers whose title matches one of four areas (uncertainty, structured data, graphs and clustering, statistical learning and optimisation) and whose program entry links a GitHub repository. 441 papers pass. `scripts/frame.py` rebuilds this from the pinned exports and checks their hashes.
2. **Screening order.** Within each area, papers are screened in ascending SHA-256 order of a fixed string, so the order is set before anyone reads a paper. Screening stops at eight eligible papers per area. 170 papers were reviewed: 32 eligible, 138 excluded, each with a reason in `pool/reviews.jsonl`.
3. **Eligibility.** Official public code and inputs, a numerical headline claim (the first quantitative claim in the abstract, followed to its table), and a workload under about four GPU-hours or $1 of Modal.
4. **Draw.** A second seeded ranking takes six papers per area and keeps two ordered reserves (`pool/draw.csv`). A reserve can enter only if a documented eligibility error is found before any run. That happened twice (`pool/replacements.jsonl`): SAGE needed a PCA file built from gated MSLS images, and ParFam's selected figure needed black-box files that are not released.
5. **Registration.** For each paper, `attempts/<id>/registration.json` fixes the claim, the published numbers, the tolerance and the command, and `cloud.sh` holds the exact script. Both are committed before the run; `scripts/modal_job.py` refuses to launch an uncommitted recipe.
6. **Tolerance.** One percentage point for bounded proportions, 5% of the published value otherwise, plus a strict direction where the paper states one.
7. **Outcomes.** Reproduced (all quantities in tolerance, direction holds); partially reproduced (some comparable measurement matches, or the direction holds); not reproduced (complete measurements, neither); could not run (no comparable number after the release attempt and a feasible recovery).
8. **Execution.** Every run happens in a disposable Modal container, so repositories, packages and data never touch the owner's metered connection. Each launch writes a `reserved` row to the shared ledger, and `scripts/billing.py` writes the provider's charge afterwards.

## 3. The 24 attempts

Each paragraph gives the claim, what ran, and the outcome. Files: `results/<id>/outcome.json` and the logs beside it.

**WGqibe5H3W, ResCP (uncertainty), partially reproduced.** Solar forecasting with an RNN: ResCP's coverage, interval width and Winkler score were all within tolerance. The release has no entry point for the split-conformal baseline it is compared against, so the comparison itself could not be rerun.

**qetBM8nLkf, Pyrregular (structured), reproduced.** ROCKET's lowest mean F1 rank across 12 classifiers was recomputed from the released per-dataset scores.

**Y1r9yCMzeA, GraphArena (graph), reproduced.** All 40 P/NP-by-model-by-size accuracy aggregates from Table 1 were rescored from the archived model answers. Every one matched, and accuracy fell from easy to hard in all 20 pairs. Getting there took seven submissions: two dependency failures, a notebook timeout, two out-of-memory kills, then task-by-task scoring.

**GBWkRRJrdu, GenBO (statistical), not reproduced.** Five-seed ALOHA regret. The run completed. GenBO reached 0.0 against a published 0.2, and VSD reached 0.4 against 0.0, which reverses the published GenBO-versus-VSD relationship. None of the four values was within tolerance.

**d8WMoi571f, MisD-CLIP (uncertainty), could not run.** The FRAMED DTD bundle on Google Drive now asks for a sign-in, and the ELEVATER host that served the benchmark splits no longer exists in DNS. The Oxford DTD archive has different splits and was not substituted. Data hosting, not the code.

**QUj0KuCumD, MixLinear (structured), partially reproduced.** All eight ETTh1 MSEs (MixLinear and SparseTSF, four horizons) matched to three decimals, and MixLinear was lower at every horizon. Its parameter count at horizon 720 was 195 against a published 176. Needed pandas 1.5.3 because current pandas broke the loader.

**9tKC0YM8sX, GraphSHAP-IQ (graph), reproduced.** The per-layer log fits of model calls against graph size on BZR, from the released counts.

**TbTJJNjumY, SIL (statistical), partially reproduced.** TSP-1000, 128 instances, released checkpoint on a T4. The Concorde reference and the greedy and PRC-10 tour costs all matched within 5%. Both gaps were higher than published: greedy 1.48% against 1.2%, PRC-10 0.76% against 0.69%. The reference mean the release computes from the released file is 23.227, against a published 23.12. PRC-50 was still running when the 2,600-second limit hit, and PRC-100 never started. Neither could be bought within the paper's remaining $1 allowance. Earlier submissions failed on a removed container image tag, and on a source archiver that needs a named driver file.

**iOMnn1hSBO, utility-driven prediction (uncertainty), partially reproduced.** CIFAR-100 penalty sums: the penalised and ratio methods matched; the base value was 27.43 against 29.15.

**L14sqcrUC3, TabReD (structured), partially reproduced.** Of the improvement-over-MLP cells, only those with released reports could be computed, and one matched. The release lacks the top-20 and augmented-recipe report folders.

**mCtfkypdm6, LinearRAG (graph), could not run.** The claim is that indexing and retrieval on 2WikiMultiHopQA make no LLM calls. Four submissions failed on dependencies missing from `requirements.txt` (click, httpx, a parquet engine). The fifth loaded 1,000 questions and 658 passages, then did not finish indexing within 2,400 seconds. spaCy's transformer NER probably ran on the single CPU core, because our recipe never asked it to use the GPU. That is our configuration, not evidence about the method. The paper had used about $0.68 of its $1, so no rerun.

**z2z9suDRjw, GOAL (statistical), partially reproduced.** Checkpoint inference on eight problems: six of sixteen single- and multi-task gaps matched (single-task CVRP, CVRPTW, MVC, JSSP; multi-task CVRP, MVC). The single-task TSP, OP, KP and UPMS gaps differed.

**Uv3efQiPBZ, Flow CP (uncertainty), partially reproduced.** Wind: FCP coverage matched (0.945 vs 0.951), and set size was 0.99 against 0.88. The MultiDimSPCI comparator is not in the release.

**alt9mSWULk, TimeSeg (structured), could not run.** The TimeX splits on Harvard Dataverse returned HTTP 403 in two sandboxes.

**nFcgay1Yo9, SFGL (graph), partially reproduced.** On the Cora five-nearest-neighbour graph the power law fitted better than the exponential, as claimed, but the in-degree exponent was 2.30 against 3.3.

**VDg6Pv4S3v, BTTA-DG (statistical, reserve for ParFam), could not run.** The released pretraining script crashes as shipped: the evaluator needs a method attribute, and the labels do not match the time crop. Both were fixed as registered. Six timed epochs then projected at least 2,250 T4-seconds for the 9-subject, 10-fold, 100-epoch pretraining, before adaptation. That is more than the paper's remaining $1 allowance, so the pre-registered budget stop fired. The cause is our budget. A local GPU would very likely manage it.

**aJ3tiX1Tu4, WR-CP (uncertainty), reproduced.** The 3.2% mean coverage gap and the 37% set-size reduction, from the 60 released split records.

**a9vey6B54y, PN-Train (structured), partially reproduced.** All four PN-Train MAEs on Metro-Traffic matched to two decimals. The STAEformer comparator's weights are not released.

**OIvg3MqWX2, UnitSphere/SCHull (graph), partially reproduced.** NestedSquares test MSE, ten trials per cell. Ten of thirteen cells finished before the 1,800-second limit; the three ComENet cells did not. SCHull (EMPNN) had the lowest MSE of the measured cells, as claimed. Its value was 0.181 against 0.068. MPNN with radius and kNN graphs matched (0.657 and 0.214). DimeNet and SphereNet were much higher than published, and one SphereNet-kNN trial diverged to 331. It took five submissions. An unpinned e3nn needed a newer torch. The authors' archived ComENet file has a typo on line 2 (`m torch_cluster`), which we fixed by restoring one word. Our recipe had skipped notebook cell 6, which is our error. One run was killed silently, and the last retry used 12 GiB. Part of the last run's time went to pip retrying an unreachable wheel index named in `requirements.txt`.

**sKvo9ZZfpe, RRNCO (statistical), partially reproduced.** All nine routing costs matched. The solver gaps need matched oracle objectives that are not released.

**Bt1vnCnAVS, LOO-StabCP (uncertainty), partially reproduced.** LOO-StabCP was faster than RO-StabCP in all four panels, as claimed. None of the eight median times was within 5%, which is expected for wall-clock times on different CPUs.

**Vp2OAxMs2s, hierarchical shPLRNN (structured), could not run.** On a T4 the fastest epoch projected 32.6 GPU-hours for the first ten-run arm alone, so the pre-registered four-hour stop fired. The screening estimate was wrong.

**E7D6uybODJ, MCbiF (graph, reserve for SAGE), partially reproduced.** Held-out R² on Sankey crossing counts: six of seven feature sets matched and stacked HF features were best, as claimed. ARI was 0.185 against 0.166. The crossing labels had to be regenerated with per-row layout seeds, which adds uncertainty.

**o1IiiNIoaA, ANaGRAM (statistical), partially reproduced.** 2-D Laplace, medians over ten seeds. Adam and SGD errors matched. ANaGRAM's median error was 7.8e-6 against 2.42e-9: five seeds reached about 1e-8 or below, and five stalled between 1.6e-5 and 4.5e-2. In this run ENGD (1.07e-6) beat ANaGRAM, so the headline ordering did not hold. L-BFGS never finished inside the 3.6-hour single-core limit, and the $1 cap ruled out a rerun. Under the protocol's text, a reversal counts as "not reproduced" only when measurements are complete. Here they are not, and two components matched, so the outcome is partial. That is a close call, worth knowing.

## 4. Analysis (`results/meta/`)

`attempts.csv` lists each paper's outcome, submissions, time and billed cost. `rates.csv` gives counts and fractions with Wilson 95% intervals, overall and by area. `comparisons.csv` gives every registered number with its discrepancy divided by its tolerance. `predictors.csv` cross-tabulates outcomes against the coding in `attempts/codes.json`: workload type, input hosting, whether the release covers the whole claim, and coded causes.

What the table shows, read with n = 24 in mind:

- Reanalysing released records or outputs worked best. All four full reproductions are in that group, and none of its papers failed to run. Of the 13 papers that needed training or optimisation, none was fully reproduced.
- Every "could not run" came from inputs that are no longer public, or from a workload over budget.
- Releases missing a comparator or a table part capped papers at partial even when every measured number matched (PN-Train, RRNCO, ResCP).
- Dependency drift was common: unpinned or missing packages broke five papers. Each case was fixable, but it used up submissions and budget. For LinearRAG, four failed setup runs used about a fifth of the paper's allowance before the main run.
- Eight papers hit a compute or time limit at some point. Three ended as could-not-run (hierarchical shPLRNN, BTTA-DG, LinearRAG). Four lost parts of the claim (ANaGRAM's L-BFGS, SIL's PRC-50/100, UnitSphere's ComENet, the full LOO-StabCP simulator). MCbiF finished only after its label regeneration was moved to three cores.

## 5. Deep dives (M4)

On 28 November the Modal cap was raised to $10. Before computing the selection, the rule was written into `PROTOCOL.md` (amendment of 28 November). It restates the 27 November rule mechanically: a paper's discrepancy is its largest |measured − published| / tolerance, leaving out wall-clock timings because hardware explains those. It adds a feasibility clause: each deep dive must fit $1.75, judged from the measured cost of a completed run, or a probe of at most $0.20 when the attempt only reanalysed released outputs. All outcomes were known when the rule was written, and the amendment says so. `scripts/select_deep_dives.py` applies it, `attempts/deep-dive-feasibility.json` holds the per-candidate evidence, and the result is in `results/meta/deep-dive-selection.json`.

**Who was picked, and who was passed over.** For deep dive one, ANaGRAM (D ≈ 64,000) and UnitSphere (D ≈ 3,300) rank first and second, but their runs had been stopped by time limits, so they fail the "completed run" condition. GenBO (D = 80, VSD 0.4 against 0.0) is next, estimated at $0.31. For deep dive two, Pyrregular (34 datasets) is out on documented evidence: the paper allots each model up to about two weeks per dataset on 32 cores. WR-CP (6 datasets) is out after a probe: about $0.10 for one of 60 splits, so about $6 per replicate. GraphArena would require querying proprietary LLM APIs. GraphSHAP-IQ (1 dataset) is feasible at $0.47.

### Deep dive one: GenBO on ALOHA (`paper/genbo/`, `results/deep-dives/GBWkRRJrdu/summary.json`)

*Original claim.* Table 4 gives five-seed mean final regrets: random mutation 3.80, CbAS 2.20, VSD 0.00, GenBO 0.20. So GenBO beats random mutation and CbAS but not VSD. We confirmed the values with a layout-preserving PDF extraction before any deep-dive run, because the plain-text extraction is garbled.

*Method.* The released `try_aloha.py` with the registered commands: |D0| = 64, B = 8, T = 10, two CPU cores. The paper's seeds (42, 666, 121, 11, 391) plus fresh seeds 0, 1 and 2, eight in total, fixed beforehand.

*Result.* Eight-seed means: GenBO 0.125, VSD 0.5, CbAS 1.5, random mutation 3.625. Only random mutation is within tolerance. GenBO < random mutation and GenBO < CbAS hold. GenBO ≥ VSD does not: GenBO is better than VSD in our runs, on the paper's seeds and on the fresh ones. Regret is an integer, so the published 0.20 is one seed with regret 1 out of five. The disagreement is one or two seeds per method. CbAS gave different regrets for seed 2 in two identical runs (3, then 2), so it is not deterministic under a fixed seed. An open explanation: Table 4 reports each method's best variant, and our VSD settings may not be that variant.

*Extension.* The round budget was halved, T = 10 to T = 5, an assumption the paper fixes to make ALOHA hard. H1 (registered): GenBO's mean stays strictly below random mutation's and CbAS's, and GenBO is not worse on at least 6 of 8 seeds in each pairing. Result: GenBO 0.25, random mutation 4.0, CbAS 1.875, VSD 1.25. GenBO was strictly lower than both weaker baselines on all 8 seeds. **H1 holds.** The claimed advantage is robust to half the budget. VSD's relative position is the part that does not reproduce.

*Limits.* An integer metric with eight seeds: one seed moves a mean by 0.125. Both stages were rerun once because the audit's log export dropped the middle of long logs, losing most regret lines. The reruns were unchanged apart from writing those lines to the returned stream. Seed 2 of the extension had been seen before its rerun, and it matched exactly. The registered outcome (not reproduced) is unchanged.

### Deep dive two: GraphSHAP-IQ complexity on BZR (`paper/graphshap/`, `results/deep-dives/9tKC0YM8sX/summary.json`)

*Original claim.* Figure 3: on BZR, layer-specific log trends fit the median log10 number of model calls per graph size for 1 to 4 layers (R² 0.99, 0.85, 0.76, 0.77). The naive cost is 2^n.

*Method.* The attempt had refitted the released per-graph records. Here we regenerated those records with the release's `complexity_analysis.evaluate_complexity` (dummy model, feature removal) for all 405 graphs at each depth. The computation has no random element, so instead of seeds we compared every regenerated row with the released file. That deviates from "several seeds", for that stated reason.

*Result.* 1,620 of 1,620 per-graph budgets are identical to the released records. R² is 0.990, 0.853, 0.759 and 0.773, all within tolerance. The regeneration cost about $0.09.

*Extension.* Depths 5 and 6, which the paper does not study. H1 (registered): R² ≥ 0.722 at both depths, and the median budget below 2^n in every size group. Result: R² rose to 0.882 and 0.929. But only 63% and 39% of the 41 size groups were below 2^n; in the rest, the median budget equals 2^n exactly (16 and 26 groups). Even at depth 4, 6 groups already equal 2^n, which we saw before the extension ran and recorded. **H1 fails.** The fit statistic improves while the saving over naive enumeration disappears for a growing share of graph sizes. The paper's claim is about depths 1 to 4, and there it holds exactly.

*Limits.* One dataset. Counts only, saying nothing about runtime or explanation quality. The extension's ceiling was raised from 1,500 to 2,400 s before it ran, after the regeneration timed depth 3 at 522 s.

## 6. Extended allowances (`results/extended/`)

The 24 registered outcomes were all obtained under the $1-per-paper allowance, and they stay as recorded. After the cap was raised, papers stopped by that allowance were rerun under a labelled amendment: each rerun registered before it ran with its own ceiling, at most $1.50 per paper and $1 per job. Each is reported as "outcome with an extended allowance" next to the registered one. `scripts/deep_dives.py` writes `results/extended/<id>/outcome.json`, and the meta-report's Table "extended" lists them.

- **LinearRAG: could not run → reproduced.** The first extended run tried spaCy on the GPU with CuPy; loading the transformer model then found no CUDA device in torch, and it stopped before NER (about $0.10). The second run dropped CuPy and gave the job four cores with four BLAS and torch threads; our sandbox setup had pinned one. NER took 461 s, indexing 546 s, and all 1,000 retrievals finished with zero intercepted LLM calls. So zero prompt and completion tokens, as claimed. The original stop was our configuration.
- **UnitSphere: partially reproduced → partially reproduced.** The three ComENet cells finished (means 0.95, 0.63 and 0.98). With all 13 cells measured, SCHull/EMPNN has the lowest test MSE, so the paper's ordering holds. Most magnitudes still miss.
- **SIL: partially reproduced → unchanged, no new measurement.** Neither larger search budget finished. PRC-50 hit Modal's own 2,400 s sandbox limit before our inner timeout, so nothing came back; `modal_job.py` now journals that case and leaves a 90 s margin. PRC-100 had started batch 6 of 16 after 54 minutes, so a full pass needs about 2.5–3 T4-hours. The registered estimate (based on the attempt's PRC-50 being "near its last step" at 23 minutes) misread the per-batch progress counter. The two jobs cost about $1.4 and bought no measurement.
- **ANaGRAM: partially reproduced → unchanged, no new measurement.** The L-BFGS arm ran on one core with a 12,000-second ceiling (about $0.79), and no seed finished. The first seed never got past XLA compilation of its scan, and each recompilation took longer than the last: 2.2, 3.6, 9.6, 20.4 and 51.3 minutes. The release pins no dependencies, and the JAX version (0.4.35) was our choice, so the environment is a plausible cause. *Both readings, stated plainly:* by PROTOCOL.md's text the outcome stays partial, because L-BFGS is unmeasured. But ENGD already beats ANaGRAM in a complete measurement, so any L-BFGS value would give "not reproduced". The adjudicator as first written, which checked direction before completeness, also gives "not reproduced". The completeness condition was added after this paper's log had been read. The headline ordering (ANaGRAM lowest) did not hold in our runs.
- **BTTA-DG: not attempted.** Pretraining projects to at least 2,250 and about 4,500 T4-seconds before adaptation. One $1 job buys about 3,900 s, and splitting the release's single training loop across jobs would change its procedure.

## 7. Questions a reviewer would ask

1. *Is 24 papers enough to say anything?* Enough to describe this sample, with wide intervals: the overall Wilson interval for "reproduced" spans roughly 7% to 36%. It is not enough to compare areas.
2. *Why only papers with a GitHub link in the program?* To keep the artifact search bounded and reproducible. This biases the sample towards authors who advertised code, which probably raises the success rate.
3. *Were papers hand-picked?* No. Both screening order and draw order come from SHA-256 ranks with a fixed prefix, recorded before screening. `scripts/check.py` recomputes the draw and refuses to proceed if it differs.
4. *Why were two reserves used?* Each time, an eligibility error (a missing gated input, a wrongly identified figure) was found before any run, which is the only case the protocol allows. Runtime failures stay in the denominator.
5. *Why one headline claim per paper?* So that each attempt can be judged mechanically against numbers fixed in advance. It does not test a paper's other claims.
6. *Is 5% tolerance fair?* It is arbitrary but fixed beforehand, and the same for every paper. `comparisons.csv` lets a reader apply a different threshold.
7. *Why is "partially reproduced" so common?* Mostly because releases did not include every number in the claim, usually the comparator, so a full match was impossible even when the measured numbers matched.
8. *Did you change authors' code?* Only where the release could not run as shipped: dependency pins, two BTTA-DG defects, a one-word import typo in UnitSphere's archived ComENet, and a named driver file for SIL. Each was registered before the rerun and is listed in the paper's registration and outcome.
9. *Could your environment explain mismatches?* Yes, for some. Timing claims (LOO-StabCP, ANaGRAM) depend on hardware. GenBO, SFGL and GOAL are worth a second look before anyone draws conclusions. The draft author notes in `outreach/` ask about exactly these points.
10. *How was the "not reproduced" verdict on GenBO reached?* The released code ran to completion with the documented five seeds and settings, and its four regrets missed tolerance with the stated ordering reversed. That is one attempt. It is not a finding that the paper is wrong.
11. *Why did some papers need many submissions?* Mostly environment problems: missing build dependencies, removed container image tags, memory limits. Each submission is logged and billed.
12. *Were any numbers typed by hand?* No. Measured values are parsed from the logs by `scripts/adjudicate.py`, and the LaTeX numbers come from `scripts/report.py`.
13. *What did it cost?* See `results/status.json` (`modal_actual_usd`) and the ledger. Every job reserved its worst case before launch.
14. *Why Modal rather than the local GPU?* The owner's connection is metered, and a bandwidth amendment moved all downloads to the cloud side.
15. *Does "could not run" blame the authors?* No. Two cases are data hosting (MisD-CLIP, TimeSeg). Three are compute beyond this audit's budget or configuration (shPLRNN, BTTA-DG, LinearRAG); BTTA-DG and LinearRAG are probably feasible with a local GPU or a better recipe.
16. *Why was L-BFGS missing for ANaGRAM?* In the attempt, the single-core run reached its time limit during JAX compilation. An extended rerun with a 12,000-second ceiling also finished no seed: XLA recompiled the scan repeatedly, with compile times growing from 2 to 51 minutes. The JAX pin is ours, because the release pins nothing.
17. *Why is ANaGRAM partial rather than not reproduced?* Only because L-BFGS is unmeasured. The protocol calls a reversal "not reproduced" only with complete measurements. That condition was added to the adjudicator after this log had been read, and the adjudicator as first written would say "not reproduced". ENGD beat ANaGRAM in our complete measurement, so completing L-BFGS could only give "not reproduced". Read it as a reversal that the protocol's wording does not let us count.
18. *Were stopping rules written after seeing logs?* The ANaGRAM, SIL, UnitSphere, LinearRAG, MisD-CLIP and BTTA-DG rules record how an already-stopped run is classified. They were written after the logs were read, and they change no target, tolerance or aggregation. Each says so.
19. *What about seeds?* Authors' seeds where released. Otherwise seed 0, or seeds 0 to n−1 for an n-seed mean. Each registration says which.
20. *Are the intervals valid for a stratified sample?* They treat the 24 papers as a simple random sample, which ignores the equal allocation across areas. Treat them as rough.
21. *What predicted failure?* Needing to train or optimise rather than reanalyse, inputs on personal file shares, and incomplete releases. These are descriptive associations in 24 papers.
22. *Can someone rerun this?* Yes. `python -B scripts/reproduce.py <id>` prints the saved outcome, or launches the committed recipe. The recipes fetch pinned commits.
23. *Why GenBO and GraphSHAP-IQ for the deep dives?* A rule written into the protocol before the selection was computed picked them, after it ruled out papers whose runs had not finished, or whose replicate would cost more than $1.75. All outcomes were already known when the rule was written; the amendment says so. Section 5 lists who was passed over and why.
24. *Was anything sent to authors or posted?* No. The `outreach/` notes are unsent drafts.
25. *What would most change the results?* For the registered outcomes, a budget per paper above $1: the extended reruns turned LinearRAG from could-not-run into reproduced. BTTA-DG still needs a budget that fits in one job, or the local GPU. MisD-CLIP needs a working DTD source. GenBO needs an author answer on the VSD variant.
