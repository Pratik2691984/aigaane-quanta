# Tripādī Path B External Scholarly Review Packet (Pre-v1.0 Audit)

- **Repository Baseline:** `5e84dc3` (`HEAD -> master`, on `05f740e` / `tripadi-v0.91`)
- **Automated Test Baseline:** `646 passed, 7 skipped` (`0 failed`) in `backend/tests/` (parametrized over all 29 corpus entries in `backend/tests/test_golden_sandhi_corpus.py`)
- **Corpus Status:** 29 test-covered entries in `GOLDEN_SANDHI_CORPUS` (`backend/engine/_golden_corpus.py`), all with `expert_reviewed=False` and self-documented `visibility_context` (`main` vs. `tripadi`).
- **Release Gate Rule:** Per `docs/TRIPADI_ACCEPTANCE.md`, automated test passes alone do **not** grant `EXPERT_VERIFIED` status or authorize tagging `tripadi-v1.0`. Independent external scholarly review is required first.

## 1. Acceptance Criteria Summary (`docs/TRIPADI_ACCEPTANCE.md`)

- **Rule-First Determinism:** Core Pāṇinian derivation, visibility/opacity gating, and conflict resolution are deterministic and free of LLM fallbacks.
- **Architectural Separation:** Parallel candidate generation (`combine_sandhi` and `invert_sandhi` with `CandidateProvenance`) remains separate from sequential derivation (`derive_sandhi` with `RuleApplication` and `DerivationOrchestrator`).
- **Distinct Visibility & Opacity Mechanisms:**
  - `8.2.1` (*pūrvatrāsiddham*) gates the Tripādī (`8.2.1–8.4.68`) relative to the *Sapādasaptādhyāyī* (`1.1.1–8.1.74`) and enforces non-decreasing linear ordering within the Tripādī.
  - `6.1.86` (*ṣatvatukor asiddhaḥ*) models local *ṣatva* / *tuk* opacity independently of the global `8.2.1` Tripādī phase gate.
  - `6.4.22` (*asiddhavad atrābhāt*) models *ābhīya* opacity without imposing sequential ordering restrictions.
- **Conflict Resolution & Rejection Provenance:** `RuleConflictResolver` resolves competing rules deterministically (*apavāda* > *utsarga*, *nitya* > *anitya*, *antaraṅga* > *bahiraṅga*, and `1.4.2` *vipratiṣedhe paraṃ kāryam* tie-breaking) and records `blocked` vs. `superseded` outcomes explicitly rather than silently dropping candidates.
- **Independent Scholarly Sign-Off:** A named external reviewer's written evaluation filed in `docs/TRIPADI_REVIEW_YYYY-MM.md` is required before tagging `tripadi-v1.0`.

## 2. Sample Derivation & Rejection Traces Across Visibility Contexts

| Input Pair | Context | Expected / Observed Behavior | Notes |
| --- | --- | --- | --- |
| `deva` + `indraḥ` | `main` | `devendraḥ` (`6.1.87`, `guna`) — `Golden case` | Pre-Tripādī *guṇa* sandhi |
| `hima` + `ālayaḥ` | `main` | `himālayaḥ` (`6.1.101`, `savarna_dirgha`) — `Golden case` | Pre-Tripādī *savarṇa-dīrgha* sandhi |
| `eka` + `ekam` | `main` | `ekaikam` (`6.1.88`, `vrddhi`) — `Golden case` | Pre-Tripādī *vṛddhi* sandhi |
| `iti` + `api` | `main` | `ityapi` (`6.1.77`, `iko_yan_aci`) — `Golden case` | Pre-Tripādī *yaṇ* sandhi |
| `tat` + `ca` | `main` | `Phase-blocked (main) — rule correctly withheld` (`8.4.40` blocked) | *Ścutva* (`8.4.40`) is in the Tripādī and withheld in `main` |
| `tat` + `ca` | `tripadi` | `tacca` (`8.4.40`, `ścutva`) — `Golden case` | Permitted when `visibility_context="tripadi"` |
| `tat` + `iti` | `main` | `Phase-blocked (main) — rule correctly withheld` (`8.2.39` blocked) | *Jaśtva* (`8.2.39`) is in the Tripādī and withheld in `main` |
| `tat` + `iti` | `tripadi` | `taditi` (`8.2.39`, `jastva`) — `Golden case` | Permitted when `visibility_context="tripadi"` |
| `tat` + `ca` | `satva_tuk` | Evaluated under `satva_tuk` context (`6.1.86` scope) | Independent of the `8.2.1` Tripādī gate |
| `rāmaḥ` + `gacchati` | `abhiya` | Evaluated under `abhiya` context (`6.4.22` scope) | Independent opacity model without order gating |

## 3. Frozen Test-Covered Golden Sandhi Corpus (`expert_reviewed=False`)

All 29 entries below are verified by `test_golden_corpus_entry_derives` in `backend/tests/test_golden_sandhi_corpus.py` and remain `expert_reviewed=False` pending scholarly review:

| ID | Input Pair | Expected Surface | Sūtra / Rule | Context | Expert Reviewed | Source Reference |
| --- | --- | --- | --- | --- | --- | --- |
| `GC-6.1.101-01` | `hima` + `ālayaḥ` | `himālayaḥ` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101; `COMBINE_CASES` |
| `GC-6.1.101-02` | `vidyā` + `ālaya` | `vidyālaya` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101; golden vector |
| `GC-6.1.87-01` | `deva` + `indraḥ` | `devendraḥ` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87; `COMBINE_CASES` |
| `GC-6.1.87-02` | `deva` + `indrah` | `devendrah` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87; canonical/ASCII pair |
| `GC-6.1.88-01` | `eka` + `ekam` | `ekaikam` | `6.1.88` (`vrddhi`) | `main` | `False` | Aṣṭādhyāyī 6.1.88; derive vector |
| `GC-6.1.77-01` | `iti` + `api` | `ityapi` | `6.1.77` (`iko_yan_aci`) | `main` | `False` | Aṣṭādhyāyī 6.1.77; `COMBINE_CASES` |
| `GC-8.4.40-01` | `tat` + `ca` | `tacca` | `8.4.40` (`ścutva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.4.40; `COMBINE_CASES` |
| `GC-8.2.39-01` | `tat` + `iti` | `taditi` | `8.2.39` (`jastva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.2.39; Tripādī vector |
| `GC-6.1.101-03` | `rāma` + `api` | `rāmāpi` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101; `COMBINE_CASES` |
| `GC-6.1.101-04` | `na` + `asti` | `nāsti` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101; `COMBINE_CASES` |
| `GC-6.1.101-05` | `kavi` + `indraḥ` | `kavīndraḥ` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101; `COMBINE_CASES` |
| `GC-6.1.101-06` | `nadī` + `īśaḥ` | `nadīśaḥ` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101; `COMBINE_CASES` |
| `GC-6.1.101-07` | `vadhu` + `udayaḥ` | `vadhūdayaḥ` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101; `COMBINE_CASES` |
| `GC-6.1.87-03` | `gaṇa` + `īśaḥ` | `gaṇeśaḥ` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87; `COMBINE_CASES` |
| `GC-6.1.87-04` | `sūrya` + `udayaḥ` | `sūryodayaḥ` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87; `COMBINE_CASES` |
| `GC-6.1.87-05` | `mahā` + `ṛṣiḥ` | `maharṣiḥ` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87; `COMBINE_CASES` |
| `GC-6.1.87-06` | `nara` + `uttamaḥ` | `narottamaḥ` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87; `COMBINE_CASES` |
| `GC-6.1.87-07` | `gaṇa` + `īśvaraḥ` | `gaṇeśvaraḥ` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87; `COMBINE_CASES` |
| `GC-6.1.77-02` | `madhu` + `ari` | `madhvari` | `6.1.77` (`iko_yan_aci`) | `main` | `False` | Aṣṭādhyāyī 6.1.77; `COMBINE_CASES` |
| `GC-6.1.77-03` | `iti` + `āha` | `ityāha` | `6.1.77` (`iko_yan_aci`) | `main` | `False` | Aṣṭādhyāyī 6.1.77; `COMBINE_CASES` |
| `GC-8.4.40-02` | `tat` + `tvam` | `tattvam` | `8.4.40` (`ścutva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.4.40; `COMBINE_CASES` |
| `GC-8.4.40-03` | `sat` + `ca` | `sacca` | `8.4.40` (`ścutva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.4.40; `COMBINE_CASES` |
| `GC-8.2.39-02` | `sat` + `iti` | `saditi` | `8.2.39` (`jastva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.2.39; `COMBINE_CASES` |
| `GC-8.2.39-03` | `tat` + `api` | `tadapi` | `8.2.39` (`jastva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.2.39; `COMBINE_CASES` |
| `GC-8.2.66-01` | `rāmaḥ` + `gacchati` | `rāmo gacchati` | `8.2.66` (`rutva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.2.66; `COMBINE_CASES` |
| `GC-8.2.66-02` | `naraḥ` + `vadati` | `naro vadati` | `8.2.66` (`rutva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.2.66; `COMBINE_CASES` |
| `GC-8.2.66-03` | `rāmaḥ` + `labhate` | `rāmo labhate` | `8.2.66` (`rutva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.2.66; `COMBINE_CASES` |
| `GC-6.1.109-01` | `naraḥ` + `api` | `naro 'pi` | `6.1.109` (`purva_rupa`) | `main` | `False` | Aṣṭādhyāyī 6.1.109; `COMBINE_CASES` |
| `GC-6.1.109-02` | `rāmaḥ` + `api` | `rāmo 'pi` | `6.1.109` (`purva_rupa`) | `main` | `False` | Aṣṭādhyāyī 6.1.109; `COMBINE_CASES` |

## 4. Reviewer Checklist

1. Confirm whether `8.2.1` (*pūrvatrāsiddham* Tripādī gate), `6.1.86` (*ṣatvatukor asiddhaḥ*), and `6.4.22` (*asiddhavad atrābhāt*) are modeled as distinct visibility/opacity mechanisms rather than a single global phase toggle.
2. Review `RuleConflictResolver` precedence (*apavāda* > *utsarga*, *nitya* > *anitya*, *antaraṅga* > *bahiraṅga*, `1.4.2` tie-breaking) and `blocked` vs. `superseded` rejection semantics against S. D. Joshi & J. A. F. Roodbergen, Paul Kiparsky, and Rishi Rajpopat.
3. Confirm `visibility_context` assignments per corpus entry (§3) are correct — in particular that `8.2.1–8.4.68` entries are `tripadi` and the rest are `main`.
4. **Open conflict-resolution question (please arbitrate):** `bhānu + udayaḥ` has two competing rules — `6.1.101` (*akaḥ savarṇe dīrghaḥ*, u+u → ū) and `6.1.77` (*iko yaṇ aci*, u → v before vowel). The engine currently derives `bhānūdayaḥ`, whereas the roundtrip test suite expected `bhānvudayaḥ`. Which is the correct Pāṇinian resolution for this pair, and does the choice depend on whether the second vowel is a suffix vs. a stem-initial vowel? (This is the one entry withheld from §3 pending your guidance.)
5. Record review findings and sign-off in `docs/TRIPADI_REVIEW_YYYY-MM.md` before `tripadi-v1.0` is considered.