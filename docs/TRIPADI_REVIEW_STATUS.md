# Tripadi v1.0 Review Status

## Sent
- 2026-12-23: Sanskrit list (`sanskrit@clemson.edu`) — subject "Request for review: Pāṇinian Tripādī sandhi derivation engine (pre-v1.0 gate)", packet pinned to commit `5e84dc3` — **awaiting response**
- Pending outreach: `indic-transliteration` (optional, for IAST/canonical-normalization angle)
- 2026-12-23: Dr. Rishi Rajpopat (targeted single-question outreach on `bhānu + udayaḥ`, 6.1.101 vs. 6.1.77) — **awaiting response**
- Pending outreach: individual Pāṇinian / Aṣṭādhyāyī scholar(s) (optional, targeted one-question outreach)

## Received
- None yet (`expert_reviewed=False` across `GOLDEN_SANDHI_CORPUS`)

## v1.0 Gate
- [ ] Reviewer response received
- [ ] Findings addressed
- [ ] `docs/TRIPADI_REVIEW_YYYY-MM.md` filed
- [ ] `engine_version` bumped to `tripadi-v1.0`
- [ ] `tripadi-v1.0` tag pushed

## Notes

- Email body and `master` match the updated packet format (Acceptance Criteria Summary bullet list and Expected / Observed Behavior trace table). The fallback link in the initial email points to `blob/5e84dc3/docs/TRIPADI_REVIEW_PACKET.md` (prior format with substantively identical content). Do not regenerate or modify `docs/TRIPADI_REVIEW_PACKET.md` or add corpus entries while external review is pending; use the current `master` link in any follow-up.
- Reviewer checklist item 4 (`bhānu + udayaḥ`, `6.1.101` vs. `6.1.77`) is open for scholarly arbitration; do not modify `RuleConflictResolver` to self-resolve it beforehand.
- Expected response window is roughly 2–6 weeks, with a single follow-up around the 2-week mark (`2027-01-06`).
