# Implementation brief

Target: Windows local-first desktop or localhost application. Python, SQLite FTS5, ExifTool, SigLIP 2; choose vector backend after profiling (exact NumPy search for small libraries, optional ANN for large libraries). Local captioning/OCR optional. Prefer a resumable job queue with per-stage status and bounded CPU/GPU concurrency.

Data entities: volumes, files, assets, metadata snapshots, embeddings (model/version/preprocessing), captions, tags (source/confidence), duplicate groups, collections, collection items, scan runs, errors. Separate asset identity from file location. Store human corrections independently of AI tags. Preserve raw metadata snapshots and provenance; distinguish unknown from false.

Taxonomy: people (adult/child, man/woman as apparent visual categories only, couple/group), animals (birds/cats/dogs etc.), plants, trees, grass, flowers, architecture, interiors, windows, houses, lamps, light, sun, objects, tools, occupations (uncertain), transport, landmarks, underwater, rain, overcast, clouds, traditions, culture, weddings, books, actions, color, composition, mood, genres. Open vocabulary retrieval is mandatory; taxonomy is not a closed search dictionary. Do not infer sensitive traits or identities.

Search examples: 'птицы в полёте на фоне неба', 'старые двери без людей', 'Geometria da luz', 'Einsamkeit in der Großstadt', 'rainy street with red umbrella', 'RAW photographs for a wabi-sabi exhibition'. Strict negative constraints require verification or unknown status; ranking alone does not establish absence.

Acceptance: compare precision@10 and recall@K on manually labeled sample queries across four languages; include ambiguous concepts, rare objects and exclusions. Compare embedding-only and hybrid search. Test file hashes before/after scan; zero unauthorized changes. Test duplicate groups, disconnected drives, incremental updates, cancellation/resume and export manifest. Report throughput and storage on actual hardware. No fixed performance claims before benchmarking.

Upstream candidates (review code, license, dependencies and security before reuse):
- https://github.com/T-Lind/photolib — Windows semantic search and ranking.
- https://github.com/robouden/imagearc — local captioning and metadata workflow; do not reuse write defaults unchecked.
- https://github.com/google-research/big_vision/blob/main/big_vision/configs/proj/image_text/README_siglip2.md — multilingual vision-language encoder.
- https://github.com/exiftool/exiftool — metadata extraction.
- https://github.com/pasqualkreher/Rollfilm — RAW-aware local photo manager.
