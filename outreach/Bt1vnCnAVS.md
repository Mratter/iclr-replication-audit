# Draft note to the authors (Bt1vnCnAVS)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/297fe652867e4897e9f1fe1cd715de19-Paper-Conference.pdf
- Code:  at commit `3b376827c77369dd3079c14734c6282c16901890`
- Claim tested: 5% relative on each median time in seconds. Strictly faster LOO in all four panels.
- Data and settings: Synthetic linear and nonlinear, n=m=d=100, RLM and SGD, 100 repetitions, seed 42.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/Bt1vnCnAVS/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| Linear/RLM/LOO-StabCP | 0.03872704473555498 | 0.0332063 | no |
| Linear/RLM/RO-StabCP | 3.608905666376514 | 2.87834 | no |
| Linear/SGD/LOO-StabCP | 0.009618370564852922 | 0.0107572 | no |
| Linear/SGD/RO-StabCP | 0.8911268640797675 | 0.61291 | no |
| Nonlinear/RLM/LOO-StabCP | 0.02996217087798811 | 0.0339746 | no |
| Nonlinear/RLM/RO-StabCP | 2.5619437066387034 | 2.95123 | no |
| Nonlinear/SGD/LOO-StabCP | 0.005890487610112781 | 0.0108613 | no |
| Nonlinear/SGD/RO-StabCP | 0.4145464793960531 | 0.620519 | no |

## Changes and limits on our side

- Full simulator stopped at the registered 60-second limit. Paired driver preserved seed, data generation, split draws, algorithm code and internal timers. CPU hardware differs from the paper.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
