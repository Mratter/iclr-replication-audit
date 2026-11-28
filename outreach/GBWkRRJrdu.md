# Draft note to the authors (GBWkRRJrdu)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/cd5dbc3c149723c417c2dc2d0f575cd7-Paper-Conference.pdf
- Code: csiro-funml/generativebo at commit `f28a6f216ba531ecd31c141f1f9a3a310a917bf5`
- Claim tested: Table 4, ALOHA. Five-seed mean final simple regret; GenBO improves on random mutation and CbAS but not VSD. Freeze these three pairwise relationships.
- Data and settings: POLI ALOHA, target score 5. Five documented seeds, ten optimization rounds, 64 initial strings, batch eight. Published Table 4 was checked by layout-preserving extraction on page 26.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/GBWkRRJrdu/cloud.sh in our audit repository).

## Outcome: not reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| genbo | 0.2 | 0 | no |
| randmut | 3.8 | 3.6 | no |
| cbas | 2.2 | 1.2 | no |
| vsd | 0.0 | 0.4 | no |

## Changes and limits on our side

- None recorded.

## Follow-up across eight seeds

With your five seeds plus seeds 0, 1 and 2, the mean final regrets were GenBO 0.125, VSD 0.500, CbAS 1.500 and random mutation 3.625. GenBO's advantage over random mutation and CbAS held. VSD stayed above GenBO. With five rounds instead of ten, GenBO beat random mutation and CbAS on every seed. We used the release's VSD defaults: were the Table 4 VSD numbers produced with a different variant or settings?

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
