# Aigaane-Quanta

Deterministic, rule-first Sanskrit grammar, prosody, Vedic/acoustic utilities, and corpus search engine (`C:\aigaane-quanta`).

## Current Baseline & v1.0 Gate

- **Release / Tag:** `tripadi-v0.91` (`05f740e`), with post-v0.91 work on `master` (`bb8cb6a` + corpus/docs/CI updates).
- **v1.0 Gate:** Independent external scholarly review per [`docs/TRIPADI_ACCEPTANCE.md`](docs/TRIPADI_ACCEPTANCE.md) using [`docs/TRIPADI_REVIEW_PACKET.md`](docs/TRIPADI_REVIEW_PACKET.md) and tracked in [`docs/TRIPADI_REVIEW_STATUS.md`](docs/TRIPADI_REVIEW_STATUS.md).
- **`/api/v3/sandhi/derive`:** Returns structured derivation results with `status`, `engine_version`, `git_commit`, and `rejections`.
- **Corpus Hygiene:** `canon.db` is staged via GCS (`gs://aigaane-kosha-storage-2026/canon/canon.db`) and kept out of Git commits.