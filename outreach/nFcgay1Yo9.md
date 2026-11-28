# Draft note to the authors (nFcgay1Yo9)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/ce3e23a212815cc1f9b7cf2b3490d715-Paper-Conference.pdf
- Code: Jianglin954/SFGL at commit `33351790bf8ebcd041ae415f15e20acb33d4c02a`
- Claim tested: Cora, Figure 5. Five cosine nearest neighbors produce a power-law fit closer than an exponential and an in-degree exponent of 3.3.
- Data and settings: 2,708 Cora records in the original LINQS content-file ordering, 1,433 unnormalized bag-of-words values as in the referenced TAPE loader. Remove the implementation self-loop, then count incoming directed edges. The release gives no fitted-bin boundaries or tail cutoff. Before execution fix 20 equally log-spaced bins from 1 to max+1, omit empty bins, divide counts by widths, and fit log density on geometric bin centers. Compare residual sums in log density on identical bins. Also report 10 and 30 bins as sensitivity checks.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/nFcgay1Yo9/cloud.sh in our audit repository).

## Outcome: partially reproduced

| Quantity | Paper | Our run | Within tolerance |
|---|---|---|---|
| alpha | 3.3 | 2.29799 | no |

## Changes and limits on our side

- None recorded.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
