# Draft note to the authors (E7D6uybODJ)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/b02e18cfaa6475b0e4faea05270b96b1-Paper-Conference.pdf
- Code: barahona-research-group/MCbiF at commit `7ff7d1df8ffe4ccc147c3d9be9dbdab1ea327c8b`
- Claim tested: Table 1, held-out regression R squared on Sankey crossing counts for 20,000 size-5, length-20 trajectories. Compare seven feature sets and the advantage of stacked HF over all six alternatives.
- Data and settings: Use released feature arrays. Regenerate missing partitions and labels with notebook seed 42, Stage 2 Crossing when positive and Stage 1 Crossing otherwise. Check the first, last, and intermediate regenerated NCE matrices against saved rows. Preserve both stratified splits and exclude zero crossings and outside-percentile observations per the release. If after 50 warm crossing labels even the fastest measured block of ten projects above four hours on one core, stop before regression. Never extrapolate an R squared.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/E7D6uybODJ/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| Partitions | 0.078 | 0.0790451 | yes |
| HF0 | 0.147 | 0.150887 | yes |
| HF1 | 0.486 | 0.487556 | yes |
| HF0 & HF1 Stacked | 0.539 | 0.531567 | yes |
| NCE | 0.392 | 0.392604 | yes |
| ARI | 0.166 | 0.185276 | no |
| MOD | 0.413 | 0.413414 | yes |

## Changes and limits on our side

- None recorded.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
