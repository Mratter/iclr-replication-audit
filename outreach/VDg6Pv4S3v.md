# Draft note to the authors (VDg6Pv4S3v)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/36eeec256f89eba9ed60cbca73ea92ed-Paper-Conference.pdf
- Code: luo-huan-123/BTTA-DG at commit `5932d026bbd8a7de106d31a6d264f4f4924537e4`
- Claim tested: Table 2 BNCI2014001. Nine-subject mean cross-subject accuracy of BTTA-DG versus OTTA.
- Data and settings: MOABB BNCI2014001 original sessions and preprocessing. Use authors’ 9 held-out subjects, 10 models and 100 epochs. Report a mean only after all nine subjects. Retain evidence for any training or runtime stop.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/VDg6Pv4S3v/cloud.sh in our audit repository).

## Outcome: could not run

## Changes and limits on our side

- The registered recovery ran: the release's own evaluator received its method string, labels matched the time crop, and six training epochs were timed on a T4. Warm epochs took 0.25 to 0.75 seconds as the crop cycles from one to four seconds. Even the fastest projects 2,248 seconds for 9 subjects, 10 folds and 100 epochs, and the epoch mean (about 0.5 s) projects about 4,500 seconds, before test-time adaptation.
- That is under the four-GPU-hour eligibility limit but over what this paper's remaining Modal allowance (about $0.87 of $1, roughly 3,400 T4-seconds including setup) and the 1,450-second sandbox can buy. The pre-registered budget stop (exit 44) fired. No accuracy was measured. The cause is the audit's budget, not the released code; on a local GPU or a larger budget this paper is likely runnable.

## Rerun with an extended allowance

The registered outcome above was obtained under a $1-per-paper cloud allowance. A later rerun with a larger allowance gave: **not attempted**. The registered outcome stands as recorded; the rerun is reported beside it.
- Pretraining projects to at least 2,248 and about 4,500 T4-seconds before adaptation. One $1 job buys about 3,900 seconds, and splitting the release's single training loop across jobs would change its procedure (PROTOCOL.md amendment of 2026-11-28).

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
