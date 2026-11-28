# Draft note to the authors (L14sqcrUC3)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/571799482291411607c54984153190b0-Paper-Conference.pdf
- Code: yandex-research/tabred at commit `b5ef15b3749f30da7a1eb8fba21a5b54d706bf32`
- Claim tested: Table 4, percentage improvement over an MLP, averaged over eight datasets. Full-feature temporal versus random versus top-20 conditions.
- Data and settings: Read per-seed test scores from published reports. Use the eight main temporal datasets. Where the paper does not identify which numbered random splits correspond to Table 4, label those cells unmeasured. No retraining. Relative improvement is 100 times the signed score difference divided by the absolute MLP score, followed by an arithmetic mean over datasets.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/L14sqcrUC3/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| temporal/mlp_ensemble | 0.67 | 0.61497 | no |
| temporal/mlp_aug_rec | -1.98 | not measured |  |
| temporal/mlp_plr | 0.61 | 0.669677 | no |
| temporal/mlp_plr_ensemble | 1.28 | 1.28955 | yes |
| temporal/tabr | -2.78 | -1.30789 | no |
| temporal/xgboost | 0.91 | 1.00052 | no |
| random/mlp_ensemble | 0.28 | not measured |  |
| random/mlp_aug_rec | -0.47 | not measured |  |
| random/mlp_plr | 0.47 | not measured |  |
| random/mlp_plr_ensemble | 0.96 | not measured |  |
| random/tabr | 0.6 | not measured |  |
| random/xgboost | 2.02 | not measured |  |
| top20/mlp_ensemble | 0.52 | not measured |  |
| top20/mlp_aug_rec | -0.13 | not measured |  |
| top20/mlp_plr | 0.69 | not measured |  |
| top20/mlp_plr_ensemble | 0.98 | not measured |  |
| top20/tabr | 1.09 | not measured |  |
| top20/xgboost | 0.97 | not measured |  |

## Changes and limits on our side

- The pinned release has no top-20 or augmented-recipe report folders. Random training runs have three distinct numbered split families and no confirmed mapping to the Table 4 split. Missing cells cannot support full agreement.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
