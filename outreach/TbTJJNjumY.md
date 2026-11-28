# Draft note to the authors (TbTJJNjumY)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/264f2e10479c9370972847e96107db7f-Paper-Conference.pdf
- Code: CIAM-Group/SIL at commit `9ec783e90a1631f7b95f84eb20f8f9751cb45c10`
- Claim tested: Table 1, Euclidean TSP 1000. Greedy and parallel reconstruction at each published budget, on 128 released Concorde-labelled instances. Lower tour costs and gaps as the search budget increases.
- Data and settings: TSP-1k checkpoint, provided ordered coordinates and Concorde reference. Author greedy parameters and PRC settings on one T4. Split published 128-case batch into 8-case batches for GPU memory; means use all 128 cases.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/TbTJJNjumY/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| oracle | 23.12 | 23.2268 | yes |
| greedy/cost | 23.396 | 23.5694 | yes |
| greedy/gap | 1.2 | 1.47506 | no |
| prc10/cost | 23.279 | 23.4027 | yes |
| prc10/gap | 0.69 | 0.757501 | no |
| prc50/cost | 23.254 | not measured |  |
| prc50/gap | 0.58 | not measured |  |
| prc100/cost | 23.217 | not measured |  |
| prc100/gap | 0.43 | not measured |  |

## Changes and limits on our side

- Rule written on 28 November after the timed-out log was read. It changes no target or tolerance. It keeps the greedy and PRC-10 means that the driver printed after all 128 instances.
- The Concorde reference mean the release computes from the released file is 23.227, against a published 23.12. That is within tolerance, but it suggests the released instances or reference values may not be exactly those behind Table 1. Our tour costs are also higher (greedy 23.569 against 23.396), so the gap mismatch is not explained by the reference alone.
- The PRC-50 pass was 23 minutes into its 128 instances when the registered 2,600-second limit ended the run, and PRC-100 had not started. The paper had used about $0.51 of its $1 limit, and PRC-50 plus PRC-100 would need more than the remaining $0.49 at the observed pace, so they were not rerun.

## Rerun with an extended allowance

The registered outcome above was obtained under a $1-per-paper cloud allowance. A later rerun with a larger allowance gave: **partially reproduced (no new measurement)**. The registered outcome stands as recorded; the rerun is reported beside it.
- Neither pass finished. PRC-50 hit Modal's 2,400 s sandbox limit and returned no output. PRC-100 reached its 3,300 s limit (exit 124) while starting batch 6 of 16 after 54 minutes, so a full pass needs about 2.5 to 3 T4-hours, and PRC-50 roughly half that. Together that is far above the $1.50 extended per-paper ceiling. Not rerun.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
