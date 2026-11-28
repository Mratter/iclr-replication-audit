# Draft note to the authors (Vp2OAxMs2s)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2025/file/d4c961804d08e55d898cce944206d455-Paper-Conference.pdf
- Code: DurstewitzLab/HierarchicalDSR at commit `e27c294fcf2157d603e7f188330fc78eea087988`
- Claim tested: Table 1, Lorenz-63. Ten runs of hierarchical shPLRNN and independent shPLRNN ensemble; medians over subjects. Both discrepancy measures should improve.
- Data and settings: The public Lorenz tensors represent 64 subjects with three varying parameters. The full registered release has 5000 epochs of 50 batches and ten initializations per arm. Check rate after the first five post-startup full epochs. If the fastest measured epoch implies over four GPU-hours for ten runs of even the first arm, stop and record the resource shortfall. Shortened optimization is not a substitute for the table.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/Vp2OAxMs2s/cloud.sh in our audit repository).

## Outcome: could not run

## Changes and limits on our side

- The fastest of five timed post-startup epochs was 2.34735 seconds on a T4. At that rate, the first ten-run arm alone projects to 32.60 GPU-hours. The pre-registered four-hour stop fired before evaluation. No discrepancy metric was measured.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
