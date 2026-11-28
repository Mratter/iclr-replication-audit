# Draft note to the authors (WGqibe5H3W)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/b0a978efeb20d33c15e31a5beee9f6df-Paper-Conference.pdf
- Code: https://github.com/RobertoNeglia/reservoir-conformal-prediction at commit `1d8e560b77890ee1fc7acad591d33b7b3e4b694f`
- Claim tested: For Solar with the RNN forecaster, ResCP makes narrower intervals and reduces the Winkler score relative to vanilla split conformal prediction while maintaining approximately nominal coverage.
- Data and settings: data/solar and reservoir_conformal_prediction/logs/base/solar/rnn/2025-07-16/17-55-58 at the pinned Git tree
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/WGqibe5H3W/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| ResCP/coverage | 0.9074 | 0.901548 | yes |
| ResCP/pi_width | 62.25 | 59.4148 | yes |
| ResCP/winkler | 104.24 | 104.776 | yes |
| SCP/coverage | 0.9037 | not measured | yes |
| SCP/pi_width | 79.15 | not measured | yes |
| SCP/winkler | 171.41 | not measured | yes |

## Changes and limits on our side

- Released environment and source, Modal CPU and seed 0. No matched SCP entry point was found. The published seed count is unspecified.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
