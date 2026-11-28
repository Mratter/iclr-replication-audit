# Draft note to the authors (alt9mSWULk)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/f4fba41b554f9aaa013c4062a1c40518-Paper-Conference.pdf
- Code: kimhwijin/TimeSeg at commit `9293a5dbb1118de35fe6d310e29ff58ba6a5a310`
- Claim tested: Table 1. SeqComb-UV saliency explanation F1, mean over the five folds, excluding class zero as in the evaluation code.
- Data and settings: Use Harvard Dataverse TimeX splits. Train the released TCN and use the 600 PPO epochs in Table 8. Code default caps the classifier at 100 epochs. Keep the five mask F1s before averaging. External comparison implementations are not in this repository. The training-free original mask is not a baseline from the paper. If the full cohort cannot finish, record observed steps, never a five-fold estimate based on fewer folds.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/alt9mSWULk/cloud.sh in our audit repository).

## Outcome: could not run

## Changes and limits on our side

- Both the Harvard Dataverse record API and the dataset-export API returned HTTP 403 in the recovery sandbox. The first run received the same response. No split file reached the released classifier or explainer.
- DataCite verifies that 10.7910/DVN/B0DEQJ is Replication Data for TimeX. The URL could also be resolved locally to confirm the access failure, without fetching any data. TimeX releases Better, FixOne, and Inline generator variants with different sampling code. None is identified as the five exact registered SeqCombSingle folds. No accuracy or F1 estimate was inferred.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
