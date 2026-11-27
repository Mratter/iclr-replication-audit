# Replication protocol

Registered 2026-11-27, before screening individual claims or running authors' code. The unit is one accepted paper and one prespecified headline comparison.

## Sampling frame

Use the accepted main-conference papers in the official [ICLR 2025 program](https://iclr.cc/static/virtual/data/iclr-2025-orals-posters.json) and [ICLR 2026 program](https://iclr.cc/static/virtual/data/iclr-2026-orals-posters.json). Keep one row per paper and year, merging duplicate presentations by OpenReview forum ID. Record source hashes and per-row reasons. This audit covers these two editions of one venue. It cannot estimate a rate for all recent ML papers.

Use four title-defined areas, in the following priority order for overlap. Case-fold the title, treat hyphens as spaces and match whole words, including regular plurals.

1. Uncertainty quantification: conformal, calibration, uncertainty.
2. Structured data: tabular, time series, forecasting.
3. Graphs and clustering: graph, clustering.
4. Statistical learning and optimization: bandit, kernel, Bayesian, optimization, gradient.

For a bounded and reproducible artifact search, require a direct public GitHub repository link in the program's project URL, abstract or event-media links. The pool therefore favors papers that advertised code in venue metadata. Preserve records outside these filters. A missing link here is evidence about indexing only. Check authorship manually. Do not substitute an unofficial implementation.

Within each area, screen in ascending SHA-256 order of UTF-8 `screen|20261127|YEAR|FORUM`, breaking ties by YEAR and FORUM. Stop at eight verified eligible papers per area or exhaustion. Preserve later rows as unscreened. Resolve earlier pending decisions before closing a stratum. Only then independently rank eligible rows by the same rule with prefix `draw`. Take the first six per area, and retain the rest in order as reserves. Interleave areas in the order above at each rank. If an area exhausts its queue, report the shortfall. A selected paper that fails at runtime stays in the denominator. Only a documented error in eligibility discovered before execution can activate the next same-area reserve. Keep both records.

## Eligibility and headline selection

Read the paper, beginning with its abstract. Take the first quantitative empirical performance claim presented as a contribution there. If it names a comparison without a number, follow it to the first main-text table or figure that directly tests it. Otherwise use the first empirical contribution in the introduction and follow the same rule. Exclude theory-only work and claims without an identifiable numerical target. Extract the metric, units, comparator, dataset, split, model, aggregation, seeds and table/figure location before execution. Record every number needed for the comparison. An explicit average across tasks, seeds or methods requires the same average. A single illustrative row cannot stand in for a benchmark-wide claim. For a general comparison illustrated separately on multiple datasets with no reported aggregate or universal claim, freeze the first dataset and primary metric in reading order and describe the scope as that dataset. Use a table over a plot for identical results. Exclude plot-only claims if a numerical target cannot be recovered from author-supplied data or labels.

Require official public code and public inputs, including checkpoints when evaluation alone tests the selected claim. Released synthetic-data generation is acceptable. Check the paper's artifact link, repository instructions and data source. Record a release tag or commit, paths and evidence for the full workload. For training claims, cached predictions alone do not qualify. Bound all required replicates, baselines and preprocessing together. A documented timing for comparable hardware, or dimensions, operation counts and memory for a small CPU workload, can support inclusion. Record assumptions. Exclude a demonstrated excess of four local GPU-hours, 8 GB VRAM, the shared host limits, or $1 on the only feasible Modal route. A CPU-only job gets at most four elapsed hours with four threads. An inaccessible source or an unresolved estimate stays pending while there is a reasonable way to check it. Distinguish missing evidence from demonstrated excess. No pilot reproduction to determine eligibility.

## Attempts and adjudication

Freeze the target values and chosen command in version control before an attempt. Review setup and runtime entry points, pin the source revision, use a separate environment and run the release unchanged first. Keep timestamped command lines, dependency and hardware versions, seeds, data identifiers, stdout, stderr, original exit status, and hashes of any patches. Record setup, run and recovery time separately. A busy GPU delays an attempt. Apply the project's storage and parallelism limits throughout. Clean up only after verifying the committed results.

Use the authors' seeds and aggregation. Use seed 0 for an unspecified single-seed result if configurable, noting the deviation. Use seeds 0 through n-1 for an explicitly reported n-seed mean with missing seeds. Retain the default when the release offers no seed control. For a mismatch check dataset version, split, preprocessing, metric implementation, seeds and hardware. Permit one documented correction and rerun within remaining compute. Report the original alongside the corrected value. A change to the scientific method or target cannot rescue a match.

For bounded proportions use an absolute tolerance of 0.01 on the unit scale (one percentage point). For other scalar metrics use 5% of the absolute published value. In either case take the larger of that tolerance and half a unit of the last displayed decimal place. For an explicitly reported difference apply the rule to that difference in its published units. Freeze any conversion from percent or percentage points first. A reversal or tie fails a strictly directional comparison even if both values are close. Use unrounded measured values and an inclusive boundary. No adjustment after inspecting results.

- **Reproduced**: all required quantities meet tolerance and the stated direction holds.
- **Partially reproduced**: a comparable measurement was obtained and at least one required component matches, or the claimed strict direction holds while magnitudes miss tolerance. Missing required components prevent a full match.
- **Not reproduced**: comparable measurements exist but meet neither rule above. A reversed or tied primary comparison with complete measurements is classified here.
- **Could not run**: no comparable metric was obtained after the documented release attempt and feasible recovery. Log where it stopped. Screening exclusions and unstarted jobs never receive an outcome.

## Analysis and extensions

Report each outcome count and fraction among all attempted papers, overall and by area. Report started but unfinished work separately. Show denominators, elapsed time, actual cloud charges and coded failure causes tied to log evidence. Report selection and hardware limits alongside those rates.

For deep dive one, take the largest absolute primary discrepancy divided by its frozen tolerance among comparable partial or non-reproductions. For deep dive two, take the reproduced paper with the largest number of distinct public datasets in the verified headline claim. Break ties by draw order. If a category is empty, use the next largest normalized discrepancy among remaining papers with comparable metrics. Study fewer if fewer qualify. Use reported seeds plus three fresh, distinct seeds in increasing order from zero when feasible. Before extra runs, register one change to a single assumption in each study, the metric, direction or null hypothesis, budget and stopping rule. Choose this change from the paper's stated scope or limitations. Log all subsequent amendments with the reason and which results were known.

## Cost

At registration, Modal lists T4 at $0.000164/s, L4 at $0.000222/s, physical CPU cores at $0.0000131/core/s and memory at $0.00000222/GiB/s for standard GPU tasks. Recheck prices and all applicable charges before reserving capacity. Bound total container-seconds including retries, charge gross usage before credits, append the worst case before launch and actual afterward, and count outstanding reservations against the $5 project cap. Use local compute by default. [Modal pricing](https://modal.com/pricing)

## Amendments

2026-11-27, during M0 screening and before any reproduction or draw: a candidate's headline procedure must be executable within the audit's operating boundaries. Record explicit operational exclusions for a required external upload or a required attack that extracts another party's private data. Keep the paper in the frame and label the reason separately from missing code, hardware limits and reproduction outcomes. The graph screening queue includes a paper whose headline procedure is a private-data reconstruction attack.

2026-11-27, during screening, the owner lowered the Modal project cap from $8 to $5 to reallocate $3 to another project. No attempts or reservations had been made. The $1 limit per paper still applies.

2026-11-27, before the draw or any run, several consecutive papers needed further evidence. Screening continued in rank order while these decisions were pending. If resolving them moves the eighth eligible paper earlier in the queue, keep the later reviews on file and stop the eligible pool at the eighth paper by screening rank. Only unresolved rows before that cutoff can affect the draw.

2026-11-27, owner-directed deviation after 38 reviews (2 eligible, 10 excluded, 26 pending), before the draw and before running paper code. Detailed feasibility investigations had held up the first attempt. Spend about three minutes of active review per paper. Check the official public repository and inputs, identify the numerical headline under the existing selection rule, and record a plausible route within the existing compute limits. Defer exact command, seed and target transcription to the pre-attempt registration. If the source, target or necessary public input cannot be identified in the time box, exclude with the specific missing evidence. This measures eligibility under a short search.

When execution or duration is the deciding uncertainty, clone the official release, inspect the install and example code, install in a paper-specific environment and try the smallest documented example. Allow up to five elapsed minutes for clone, setup and example together. Record commands, limits, elapsed time, exit status, and the stage reached. Stop on a documented prerequisite incompatible with this host or project. Use a completed example to judge full-workload plausibility only when its scale is relevant. Where a feasible permitted alternative exists, try it within the bound. Identify infrastructure interruptions separately and retry them. A pre-draw failure excludes the paper with the observed reason. It contributes no reproduction outcome. Keep smoke measurements out of headline adjudication. The seed, screening order, eight-eligible stopping rule, six selections per area, ordered reserves and tolerance rules still apply.

2026-11-27, before the draw. Some oral program entries use a presentation-specific forum ID for a paper that also has a poster entry. Preserve the frozen frame. When year, title, authors and repository match, retain the ordinary paper forum ID and screen the presentation alias as a duplicate. Check uniqueness by paper title and year before freezing the draw.

2026-11-27, during screening and before any reproduction: freeze each area's six selections and ordered reserves immediately when its registered stopping rule is met. Start the globally first attempt when the uncertainty area closes. The remaining areas can be screened during environment setup. Their membership and ranks are independently determined by the registered seeds and cannot affect the first attempt. The final interleaved draw must agree with every frozen area file. This scheduling deviation avoids holding a determined selection behind unrelated setup work. Later areas retain their original screening and stopping rules.
