# Draft note to the authors (sKvo9ZZfpe)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/9446c291a8744a125a0bda5b18f4d5a1-Paper-Conference.pdf
- Code: ai4co/real-routing-nco at commit `823d510dadf4dd711730ec4fbf337c356a0de6ae`
- Claim tested: Table 1 RRNCO, three routing tasks and three test conditions. Recompute routing costs. Compare solver gaps when matched oracle objectives are available.
- Data and settings: Run the checkpoint for each task, n=100, seed3333 release partitions, eight augmentations and released multistart greedy evaluation. Use released averaged cost, batch 32. Published LKH3/PyVRP numbers cannot substitute for measured oracles. No fitting on the test sets.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/sKvo9ZZfpe/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| atsp/in_distribution/cost | 39.078 | 39.0752 | yes |
| atsp/in_distribution/gap | 1.799 | not measured |  |
| atsp/out_of_distribution/cost | 39.785 | 39.7857 | yes |
| atsp/out_of_distribution/gap | 2.268 | not measured |  |
| atsp/in_distribution_cluster/cost | 12.444 | 12.4452 | yes |
| atsp/in_distribution_cluster/gap | 2.25 | not measured |  |
| rcvrp/in_distribution/cost | 72.145 | 72.1398 | yes |
| rcvrp/in_distribution/gap | 3.45 | not measured |  |
| rcvrp/out_of_distribution/cost | 73.01 | 73.0044 | yes |
| rcvrp/out_of_distribution/gap | 3.578 | not measured |  |
| rcvrp/in_distribution_cluster/cost | 23.282 | 23.2796 | yes |
| rcvrp/in_distribution_cluster/gap | 3.231 | not measured |  |
| rcvrptw/in_distribution/cost | 122.466 | 122.485 | yes |
| rcvrptw/in_distribution/gap | 3.736 | not measured |  |
| rcvrptw/out_of_distribution/cost | 122.986 | 123.007 | yes |
| rcvrptw/out_of_distribution/gap | 3.775 | not measured |  |
| rcvrptw/in_distribution_cluster/cost | 40.937 | 40.9331 | yes |
| rcvrptw/in_distribution_cluster/gap | 4.29 | not measured |  |

## Changes and limits on our side

- The published heuristic references have multi-hour run times. Missing solver objectives prevent verification of the gaps and a full comparative reproduction.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
