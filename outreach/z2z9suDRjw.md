# Draft note to the authors (z2z9suDRjw)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/826aea2253363fe04e8c4991b2a8869e-Paper-Conference.pdf
- Code: naver/goal-co at commit `f9bd6ae5cc540d664f6da908d375a4d45ab82805`
- Claim tested: Table 1. Recompute GOAL single-task and multitask objective gaps for each of eight problems. The seven-of-eight claim in the text compares with all external baselines, not just the multi-task policy.
- Data and settings: 128 released cases per task; checkpoint inference only. Deterministic seed 0 for unspecified seed. ATSP task uses the release identifier tsp. Units are percent gap relative to the included oracle.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/z2z9suDRjw/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| single/tsp | 0.3 | 0.19547 | no |
| single/cvrp | 2.34 | 2.26898 | yes |
| single/cvrptw | 2.61 | 2.69318 | yes |
| single/op | -0.04 | -0.35314 | no |
| single/kp | 0.1 | 0.12532 | no |
| single/mvc | 0.23 | 0.23689 | yes |
| single/upms | 2.82 | 1.36407 | no |
| single/jssp | 2.73 | 2.79992 | yes |
| multi/tsp | 0.91 | 0.52663 | no |
| multi/cvrp | 3.16 | 3.14094 | yes |
| multi/cvrptw | 3.82 | 2.92016 | no |
| multi/op | 0.43 | 0.25202 | no |
| multi/kp | 0.12 | 0.13624 | no |
| multi/mvc | 0.37 | 0.36095 | yes |
| multi/upms | 3.84 | 2.07722 | no |
| multi/jssp | 4.13 | 3.45451 | no |
| single_best_vs_all_methods | 7 | not measured |  |

## Changes and limits on our side

- The released checkpoints cover both GOAL arms. Independently rerunning all external comparator methods from Table 1 is outside this attempt. The published count is retained as unmeasured.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
