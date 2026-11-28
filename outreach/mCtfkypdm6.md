# Draft note to the authors (mCtfkypdm6)

Status: DRAFT. Not sent. The owner reviews every result before any contact.

Dear authors,

We are running an independent replication audit of a random sample of ICLR 2025 and 2026 papers that released code. Your paper was drawn by a seeded procedure, not chosen. We tried to rerun one headline comparison and did not obtain a full match. That is a fact about one attempt in our environment, and we would value your view on what might differ.

## What we ran

- Paper: https://proceedings.iclr.cc/paper_files/paper/2026/file/ee1955739b91db042e659b6f782a5e79-Paper-Conference.pdf
- Code: DEEP-PolyU/LinearRAG at commit `bcc94e66c221f798801255efba09311d6fbcd8d6`
- Claim tested: 2WikiMultiHopQA Table 2. Complete indexing and retrieval without an LLM call. Exclude answer generation.
- Data and settings: Use all questions and chunks in the public 2wikimultihop release, all-mpnet-base-v2 embeddings and en_core_web_trf NER. Pass a counting LLM object whose infer method raises immediately, preventing external requests. A completed index and retrieval for every question with zero intercepted calls implies zero prompt and completion tokens. Any call or partial run is inconclusive for absolute counts.
- Environment: an isolated Modal container built from the release instructions (the exact script is attempts/mCtfkypdm6/cloud.sh in our audit repository).

## Outcome: could not run

## Changes and limits on our side

- The fifth submission installed every dependency, loaded 1,000 questions and 658 passages, and entered LinearRAG indexing with en_core_web_trf NER and all-mpnet-base-v2 on a T4 container with one CPU core. No index_done line appeared before the registered 2,400-second limit (exit 124), so neither the zero-call outcome nor any retrieval was observed. No counted LLM call was reached.
- The earlier four submissions failed on dependencies missing from requirements.txt (spaCy CLI's click, httpx, a parquet engine). After this run the paper had used about $0.68 of its $1 limit, less than one more run of the same length, so no further attempt was made. The likely cause is our configuration: spaCy's transformer pipeline probably ran on the single CPU core, because the recipe did not call spacy.prefer_gpu. Treat this as a budget and environment stop, not evidence about the method.

## Rerun with an extended allowance

The registered outcome above was obtained under a $1-per-paper cloud allowance. A later rerun with a larger allowance gave: **could not run**. The registered outcome stands as recorded; the rerun is reported beside it.

## Questions

1. Do the commit, data source and settings above match those behind the reported numbers?
2. Are there seeds, preprocessing steps or files that the release does not include?
3. If a value differs, is there a known source of variation we should account for?

Thank you for releasing your code. [Owner name and contact to be added by the owner.]
