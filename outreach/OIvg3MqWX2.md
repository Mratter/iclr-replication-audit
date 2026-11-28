# Draft note to the authors (OIvg3MqWX2)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/59ac7b4faef41e5c49d4fee24f3e8fbb-Paper-Conference.pdf
- Code: Utah-Math-Data-Science/UnitSphere at commit `c54be6c4c377d1383225ed73de1d59e62aa58a54`
- Claim tested: Table 2. NestedSquares single-layer test MSE for all 13 reported architecture and graph combinations, averaged over ten trials. SCHull gives the lowest test MSE.
- Data and settings: Original eight-node nested-square generation and 6/2/2 split, 100 Adam epochs, ten trials, best validation loss, test MSE. Preserve released k=4 on the first shape and k=3 on the second. The MPNN ignores the notebook cutoff loop variable; use the first replicate of the ten-trial batch. For distance-sensitive models preselect cutoff 5, the first notebook setting. The paper does not list the per-model cutoff. Capture returned unrounded MSEs. Preserve any ten-trial cells completed before the time limit.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/OIvg3MqWX2/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| mpnn/radius | 0.657 | 0.656929 | yes |
| mpnn/knn | 0.213 | 0.213891 | yes |
| mpnn/voronoi | 0.281 | 0.310027 | no |
| empnn/unitsphere | 0.068 | 0.180544 | no |
| dimenet/radius | 0.281 | 1.06685 | no |
| dimenet/knn | 0.281 | 1.13983 | no |
| dimenet/voronoi | 0.292 | 1.14214 | no |
| spherenet/radius | 0.661 | 0.981109 | no |
| spherenet/knn | 0.45 | 75.0403 | no |
| spherenet/voronoi | 0.494 | 0.691501 | no |
| comenet/radius | 0.885 | not measured |  |
| comenet/knn | 0.502 | not measured |  |
| comenet/voronoi | 0.816 | not measured |  |

## Changes and limits on our side

- Rule written on 28 November after the timed-out log was read. It changes no target or tolerance. It applies the registered ten-trial means to the ten architecture and graph cells that finished (SCHull EMPNN, MPNN, DimeNet and SphereNet).
- Corrections before this run: e3nn pinned to 0.5.1, one-word import fix in the archived ComENet file, the audit's omitted notebook cell 6 restored, and memory raised to 12 GiB after a silent kill. The SphereNet kNN cell contains diverged trials (test MSE up to 331), and they are kept as the release produced them.
- The registered 1,800-second limit ended the run during the ComENet cells. Part of that time went to requirements.txt retrying an unreachable data.dgl.ai wheel index (SSL EOF) before the fallback installs. Project spend after this run left about $0.29 under the $5 cap, which is too little for a rerun, so the three ComENet cells are unmeasured.

## Rerun with an extended allowance

The registered outcome above was obtained under a $1-per-paper cloud allowance. A later rerun with a larger allowance gave: **partially reproduced**. The registered outcome stands as recorded; the rerun is reported beside it.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
