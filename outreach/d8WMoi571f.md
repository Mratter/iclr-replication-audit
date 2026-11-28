# Draft note to the authors (d8WMoi571f)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/5393eaf0b723278738788520ec54e4b4-Paper-Conference.pdf
- Code: huangJC0429/MisD-CLIP at commit `02960e9058f631e2a4c2c1bb82de8246c71801ba`
- Claim tested: Table 1 few-shot DTD misclassification AUROC. Compare LMN and zero-shot CLIP and retain the three published few-shot comparators.
- Data and settings: FRAMED DTD data, 16 labels per class, ViT-B/32, released split 500 and optimization seed 1. Use the DTD branch of the official scripts. Keep FRAMED indices in the class folders. If an external comparator lacks a released driver, mark its value unmeasured.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/d8WMoi571f/cloud.sh in our audit repository).

## Outcome: could not run

## Changes and limits on our side

- The registered FRAMED DTD bundle (Google Drive id 1_ns7regg8dfAAGmYcmCXa5ryuJeOoug-) refused gdown in both sandboxes. On 28 November a capped request from the audit PC was redirected to a Google sign-in page, so the file is not public at present.
- The documented fallback, the ELEVATER DTD split registry at cvinthewildeus.blob.core.windows.net, failed DNS resolution in the sandbox and from the audit PC (non-existent domain). The original Oxford DTD archive has different splits and was not substituted, because the registered few-shot split seed 500 is defined on the FRAMED/ELEVATER split. No AUROC was computed. The cause is data hosting, not the released code.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
