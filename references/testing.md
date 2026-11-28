# Acceptance and regression tests

Use synthetic fixtures and a small explicitly approved real archive. Record environment, model revision, query set, expected outcomes, actual outcomes and failures. No claims of successful execution without evidence.

| Test | Required outcome |
|---|---|
| Original and existing sidecar hashes before/after scan | Identical |
| Permission errors, broken links, junctions, cloud placeholders | Reported; no unauthorized traversal |
| RAW CR3/CR2, JPEG, TIFF, HEIC, Unicode paths | Decode where supported; otherwise explicit error |
| Offline drive and changed drive letter | Searchable index; correct volume resolution |
| Interrupted scan and restart | Resume without duplicate records |
| File changed during scan | Retry or mark unstable |
| Identical and near-duplicate images | Distinct groups; no deletion |
| Existing XMP with edits and custom namespaces | Preserve existing fields; rollback on failure |
| Four-language search | Report precision@10 and recall@K on labeled queries per language |
| Negation, counts, rare classes, abstract theme | No unverified strict matches; unknown shown |
| Exhibition selection | Diversified, traceable shortlist; user-controlled order |
| Export filename collisions | No overwrite; manifest with source paths and hashes |
| Local-only inference | No external transmission of archive content |

Benchmark index speed, query latency, storage, RAM and GPU on actual hardware. Compare embedding-only versus hybrid retrieval and report negative results. Use separate tuning and evaluation queries. For subjective exhibition themes, use human relevance judgments and report disagreements rather than claiming ground truth. Structural package validation is separate from runtime acceptance.
