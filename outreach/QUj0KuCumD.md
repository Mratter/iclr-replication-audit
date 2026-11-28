# Draft note to the authors (QUj0KuCumD)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/7db2348b5bfeca620aa7327df815adcc-Paper-Conference.pdf
- Code: aitianma/MixLinear at commit `42dbb98a5bbe64c13bc75b3cc07a9dc4acf20106`
- Claim tested: Tables 1 and 5, ETTh1 multivariate forecasts. Lower MixLinear MSE at every horizon with fewer parameters at 720.
- Data and settings: ETDataset ETTh1, hash checked on Modal. Released single-run seed 2023, chronological split, training-set scaler. Record both implementations at horizon 720 with PyTorch numel. Use one GPU and serialize released commands, setting device 0 and zero loader workers.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/QUj0KuCumD/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| MixLinear/96 | 0.351 | 0.351451 | yes |
| MixLinear/192 | 0.395 | 0.395342 | yes |
| MixLinear/336 | 0.411 | 0.410758 | yes |
| MixLinear/720 | 0.423 | 0.423407 | yes |
| SparseTSF/96 | 0.362 | 0.362273 | yes |
| SparseTSF/192 | 0.403 | 0.403821 | yes |
| SparseTSF/336 | 0.434 | 0.434525 | yes |
| SparseTSF/720 | 0.426 | 0.426441 | yes |
| MixLinear/params | 176 | 195 | no |
| SparseTSF/params | 925 | 925 | yes |

## Changes and limits on our side

- Before the first training batch, current pandas interpreted the positional parameter in Series.apply as an argument iterable. Use pandas 1.5.3 with NumPy 1.26.4, the same PyTorch version from its official image, without altering the released loader or selected columns.
- The 720-step SparseTSF fit was blocked by the audit parameter counter requesting an absent d_model. Its linear branch does not use this field. Instantiate that branch with it present, run only the unfinished fit and join the two logs by model and horizon.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
