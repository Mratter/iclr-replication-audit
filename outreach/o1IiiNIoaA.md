# Draft note to the authors (o1IiiNIoaA)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/38b445e98823a02479582302ee3aa8e4-Paper-Conference.pdf
- Code: IloneM/ANaGRAM at commit `ab2a717f5f92b4688b93dcf821388c29ee4f5b9e`
- Claim tested: 2D Laplace. Figure 1 and Appendix Table 1, terminal median absolute L2 errors over ten initializations. Report elapsed optimization time per seed using the authors’ timer, with single-core CPU hardware as a limitation.
- Data and settings: Release scripts, all ten seeds, 900 interior and 120 boundary training points, float64. Use identical published update counts; final diagnostics at update 2000 or 20000. Timing target is reported full CPU run time; use median run time and document the unspecified time aggregation.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/o1IiiNIoaA/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| anagram | 2.42e-09 | 7.79885e-06 | no |
| adam | 0.00205 | 0.00204209 | yes |
| engd | 1.31e-06 | 1.07017e-06 | no |
| sgd | 0.0425 | 0.0425146 | yes |
| lbfgs | 0.0115 | not measured |  |
| seconds/anagram | 125 | 70.185 | no |
| seconds/adam | 244 | 267.195 | no |
| seconds/engd | 188 | 194.465 | yes |
| seconds/sgd | 413 | 479.385 | no |
| seconds/lbfgs | 195 | not measured |  |

## Changes and limits on our side

- Rule written on 28 November after the timed-out log was read, by the next session. It changes no target, tolerance or aggregation: it applies the registered ten-seed medians to the four optimizers whose ten seeds all completed (ANaGRAM, ENGD, Adam, SGD).
- Timing targets were measured on the authors' hardware; this run used one Modal CPU core.
- L-BFGS did not finish a seed before the registered 12,900-second single-core limit. Two XLA compilations of its scan took 4.7 and 10.1 minutes. The run cost $0.854 of the $1 per-paper limit, and ten L-BFGS seeds cannot be bought with the remaining $0.146, so L-BFGS was not rerun.

## Rerun with an extended allowance

The registered outcome above was obtained under a $1-per-paper cloud allowance. A later rerun with a larger allowance gave: **partially reproduced (no new measurement)**. The registered outcome stands as recorded; the rerun is reported beside it.
- No L-BFGS seed finished within the 12,000-second ceiling (exit 124). The first seed never got past XLA compilation of its scan, and each recompilation took longer than the last. A plausible cause is our own environment: the release does not pin JAX, and the audit chose jax 0.4.35.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
