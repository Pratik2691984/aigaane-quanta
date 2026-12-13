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
