# Draft note to the authors (Uv3efQiPBZ)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/b95866d282e9667f9ea534cf243d7f93-Paper-Conference.pdf
- Code: Jayaos/flow_cp at commit `7f214bd9ce4cf4f3a5c0bf2246c9c102335b33e0`
- Claim tested: Table 1, first Wind condition. FCP vs MultiDimSPCI at 95% coverage, 2D LOO bootstrap.
- Data and settings: Released five-fold LOO base predictions. Run every training and evaluation cell selected by the Wind LOO notebook, guidance 1.1 and 4096 Monte Carlo samples. Dataset, seed handling and aggregation are the authors’. Require every fold result for a five-fold mean.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/Uv3efQiPBZ/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| coverage | 0.951 | 0.945455 | yes |
| size | 0.88 | 0.99018 | no |
| baseline_coverage | 0.953 | not measured |  |
| baseline_size | 1.31 | not measured |  |

## Changes and limits on our side

- The public FCP code provides the five paired predictions and FCP evaluator. No matching MultiDimSPCI run or per-fold results were identified in this release.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
