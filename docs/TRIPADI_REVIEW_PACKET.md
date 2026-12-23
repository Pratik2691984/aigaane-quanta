# Tripādī Path B External Scholarly Review Packet (Pre-v1.0 Audit)

- **Repository Baseline:** `ee696a7` (`HEAD -> master`, on `05f740e` / `tripadi-v0.91`)
- **Automated Test Baseline:** `618 passed, 7 skipped` (`0 failed`) in `backend/tests/`
- **Corpus Verification:** Every entry in §3 is asserted by `test_every_golden_corpus_entry_derives_with_golden_label` to derive to its `expected_surface` in its declared `visibility_context` (`main` or `tripadi`). The corpus is **not expert-reviewed**; that is what this packet requests.
- **Release Gate:** Per `docs/TRIPADI_ACCEPTANCE.md`, automated test passes alone do **not** grant `EXPERT_VERIFIED` status or authorize tagging `tripadi-v1.0`. Independent external scholarly review is required first.

## 1. Acceptance Criteria Reference

# Tripādī Path B Acceptance & Verification Criteria

## Scope & Architectural Boundaries
- **Parallel Candidate Generators (`combine_sandhi`, `invert_sandhi`)**: Remain untouched as parallel candidate generators emitting `CandidateProvenance` into `state.candidates` when `state` is provided, with `state=None` behavior preserved.
- **Sequential Derivation Engine (`derive_sandhi`)**: Applies one rule step at a time onto an evolving form, recording committed `RuleApplication` events into `state.applications` and `RuleRejection` events into `state.rejections`.
- **Conflict Resolution (`RuleConflictResolver`)**: Models *apavāda* > *utsarga*, *nitya* > *anitya*, *antaraṅga* > *bahiraṅga*, and *vipratiṣedhe paraṃ kāryam* (`1.4.2`) for equal-strength ties.

## Independent Visibility & Opacity Frameworks
1. **8.2.1 (*pūrvatrāsiddham*) Tripādī Phase Gate**: Rules in `8.2.1–8.4.68` are gated in `"main"` visibility context and fire once `"tripadi"` context is active.
2. **6.1.86 (*ṣatvatukor asiddhaḥ*) Local Suspension**: Modeled via `"satva_tuk"` visibility context independently of the `8.2.1` Tripādī phase gate.
3. **6.4.22 (*asiddhavad atrābhāt*) Opacity**: Modeled via `"abhiya"` visibility context without imposing a linear sūtra-order restriction.

## Scholarly Cross-References & Tag Gate
- Cross-checked against Aṣṭādhyāyī scholarship including S. D. Joshi & J. A. F. Roodbergen, Paul Kiparsky, and Rishi Rajpopat.
- **Tag Gate**: Automated `pytest` verification alone does not confer `EXPERT_VERIFIED` status. Tag `tripadi-v0.9` when code/test verification is complete prior to external expert review; tag `tripadi-v1.0` only after independent expert review and live verification are complete.

## 2. Sample Derivation & Rejection Traces

| Input Pair | Context | Derived Surface | Fired Sūtra / Rule | Orchestrator Status | Rejections |
| --- | --- | --- | --- | --- | --- |
| `deva` + `indraḥ` | `main` | `devendraḥ` | `6.1.87` (`guna`) | `Golden case` | none |
| `hima` + `ālayaḥ` | `main` | `himālayaḥ` | `6.1.101` (`savarna_dirgha`) | `Golden case` | none |
| `eka` + `ekam` | `main` | `ekaikam` | `6.1.88` (`vrddhi`) | `Golden case` | none |
| `iti` + `api` | `main` | `ityapi` | `6.1.77` (`iko_yan_aci`) | `Golden case` | none |
| `tat` + `ca` | `main` | `None` | `None` (`None`) | `Phase-blocked (main) — rule correctly withheld` | 8.4.40:blocked(main) |
| `tat` + `ca` | `tripadi` | `tacca` | `8.4.40` (`ścutva`) | `Golden case` | none |
| `tat` + `iti` | `main` | `None` | `None` (`None`) | `Phase-blocked (main) — rule correctly withheld` | 8.2.39:blocked(main) |
| `tat` + `iti` | `tripadi` | `taditi` | `8.2.39` (`jastva`) | `Golden case` | none |
| `tat` + `ca` | `satva_tuk` | `None` | `None` (`None`) | `Phase-blocked (satva_tuk) — rule correctly withheld` | 8.4.40:blocked(satva_tuk) |
| `rāmaḥ` + `gacchati` | `abhiya` | `None` | `None` (`None`) | `Phase-blocked (abhiya) — rule correctly withheld` | 8.2.66:blocked(abhiya) |

Note: `tat + ca` in `main` correctly returns `Phase-blocked (main)` because `8.4.40` falls in the `8.2.1` Tripādī phase gate. The same pair in `tripadi` yields `tacca` (`Golden case`). This is Pāṇinian discipline, not a coverage gap.

## 3. Frozen Test-Covered Golden Sandhi Corpus (`expert_reviewed=False`)

| ID | Input Pair | Expected Surface | Sūtra / Rule | Context | Expert Reviewed | Source Reference |
| --- | --- | --- | --- | --- | --- | --- |
| `GC-6.1.101-01` | `hima` + `ālayaḥ` | `himālayaḥ` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101 (akaḥ savarṇe dīrghaḥ); test_sandhi_roundtrip.COMBINE_CASES |
| `GC-6.1.101-02` | `vidyā` + `ālaya` | `vidyālaya` | `6.1.101` (`savarna_dirgha`) | `main` | `False` | Aṣṭādhyāyī 6.1.101 (akaḥ savarṇe dīrghaḥ); sandhi combine golden vector |
| `GC-6.1.87-01` | `deva` + `indraḥ` | `devendraḥ` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87 (ād guṇaḥ); test_sandhi_roundtrip.COMBINE_CASES |
| `GC-6.1.87-02` | `deva` + `indrah` | `devendrah` | `6.1.87` (`guna`) | `main` | `False` | Aṣṭādhyāyī 6.1.87 (ād guṇaḥ); test_sandhi_derive canonical/ASCII pair |
| `GC-6.1.88-01` | `eka` + `ekam` | `ekaikam` | `6.1.88` (`vrddhi`) | `main` | `False` | Aṣṭādhyāyī 6.1.88 (vṛddhir eci); test_sandhi_derive vector |
| `GC-6.1.77-01` | `iti` + `api` | `ityapi` | `6.1.77` (`iko_yan_aci`) | `main` | `False` | Aṣṭādhyāyī 6.1.77 (iko yaṇ aci); test_sandhi_roundtrip.COMBINE_CASES |
| `GC-8.4.40-01` | `tat` + `ca` | `tacca` | `8.4.40` (`ścutva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.4.40 (stoḥ ścunā ścuḥ); test_sandhi_roundtrip.COMBINE_CASES |
| `GC-8.2.39-01` | `tat` + `iti` | `taditi` | `8.2.39` (`jastva`) | `tripadi` | `False` | Aṣṭādhyāyī 8.2.39 / 8.2.39-8.4.68 Tripādī jastva vector |

## 4. Reviewer Checklist

1. Confirm whether `8.2.1` (*pūrvatrāsiddham* Tripādī gate), `6.1.86` (*ṣatvatukor asiddhaḥ*), and `6.4.22` (*asiddhavad atrābhāt*) are modeled as distinct visibility/opacity mechanisms rather than a single global phase toggle.
2. Review `RuleConflictResolver` precedence (*apavāda* > *utsarga*, *nitya* > *anitya*, *antaraṅga* > *bahiraṅga*, `1.4.2` tie-breaking) and `blocked` vs. `superseded` rejection semantics against S. D. Joshi & J. A. F. Roodbergen, Paul Kiparsky, and Rishi Rajpopat.
3. Confirm the `visibility_context` assignment per corpus entry (§3) is correct — in particular that `GC-8.4.40-01` and `GC-8.2.39-01` are Tripādī-gated and the rest are `main`.
4. Record review findings and sign-off in `docs/TRIPADI_REVIEW_YYYY-MM.md` before `tripadi-v1.0` is considered.
