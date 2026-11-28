# Draft note to the authors (a9vey6B54y)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/1fb38e9c776b5ff18511a284570b15c8-Paper-Conference.pdf
- Code: cwang-nus/PN-Train at commit `7344a558ccf9b0dac275a36abcfbda98d9068b1f`
- Claim tested: Metro-Traffic Table 2 holiday and non-holiday MAE, PN-Train before and after pattern neuron optimization, alongside the independent STAEformer comparator.
- Data and settings: Use the release checkpoint as the pre-PNO model, then run the documented detector and fine-tuner. The unaltered STAEformer comparator requires different model weights. Load all split records and use release configuration and inverse scaler.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/a9vey6B54y/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| pn/holiday | 430.4 | 430.398 | yes |
| pn/ordinary | 203.62 | 203.616 | yes |
| pre_pno/holiday | 446.04 | 446.045 | yes |
| pre_pno/ordinary | 208.84 | 208.842 | yes |
| staeformer/holiday | 443.23 | not measured |  |
| staeformer/ordinary | 210.41 | not measured |  |

## Changes and limits on our side

- Only one Metro-Traffic checkpoint is in the official release folder. The pre-PNO network is the PN-Train ablation; it cannot supply unrelated STAEformer predictions.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
