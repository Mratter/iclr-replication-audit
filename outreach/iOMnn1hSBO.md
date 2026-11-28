# Draft note to the authors (iOMnn1hSBO)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/0c6b452f1bbfb6905f6bac957d73b321-Paper-Conference.pdf
- Code: cmpatino/utility_driven_prediction at commit `f584ba664bdf9b965e91bfc363dc0dc40a602be5`
- Claim tested: Table 4. On CIFAR100 the sum of penalties drops from base to penalized conformal and again with the separable ratio method. The third quantity is a loss, not a quotient of the previous two.
- Data and settings: Use init_scores_cifar and the released alpha=0.1, lambda in {0,0.01}, default random seed 42. Run the release config initially. For Table 4 isolate the Cumulative and NeymanPearson methods and set n_trials=10. Compute within-trial test means and then their median.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/iOMnn1hSBO/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| base | 29.146 | 27.4271 | no |
| penalized | 6.915 | 7.13248 | yes |
| ratio_method | 4.442 | 4.27068 | yes |

## Changes and limits on our side

- After observing 30.96164, 7.1464 and 4.15124, source inspection showed that the release consumes a calibration shuffle even for each omitted method. Preserve the complete released method grid and skip expensive irrelevant predictions after each draw. Retain both runs. Same ten trials, inputs and thresholds.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
