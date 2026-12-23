# Tripādī Path B — External Scholarly Review Outreach Templates

Send **one message per recipient/channel** (do not mass-send). Independent external scholarly review per `docs/TRIPADI_ACCEPTANCE.md` is required before tagging `tripadi-v1.0`.

## 1. Sanskrit Mailing List (`sanskrit@clemson.edu`)

**Subject:** Request for review: Pāṇinian Tripādī sandhi derivation engine (pre-v1.0 gate)

I am developing a deterministic, rule-first Pāṇinian sandhi derivation engine (no LLM fallbacks) on `aigaane-quanta` (baseline `bb8cb6a`, tag `tripadi-v0.91`). It models `8.2.1` (*pūrvatrāsiddham* Tripādī gate), `6.1.86` (*ṣatvatukor asiddhaḥ*), and `6.4.22` (*asiddhavad atrābhāt*) as distinct visibility/opacity contexts alongside a conflict resolver cross-checked against S. D. Joshi & J. A. F. Roodbergen, Paul Kiparsky, and Rishi Rajpopat.

Before tagging `tripadi-v1.0`, I would appreciate external review of `docs/TRIPADI_REVIEW_PACKET.md` (attached or linked), focusing on:
1. Distinctness and faithfulness of the `8.2.1`, `6.1.86`, and `6.4.22` visibility/opacity models.
2. Conflict-resolver precedence and `blocked` vs. `superseded` rejection semantics.
3. `visibility_context` assignments per golden corpus entry.

Written feedback filed in `docs/TRIPADI_REVIEW_YYYY-MM.md` with attribution serves as the scholarly review gate for `v1.0`.

## 2. Individual Scholar

**Subject:** Request for scholarly review of Tripādī sandhi implementation

Dear Dr. [Name],

I have implemented a deterministic Pāṇinian sandhi derivation engine referencing [specific paper/chapter/concept] alongside `docs/TRIPADI_ACCEPTANCE.md` and `docs/TRIPADI_REVIEW_PACKET.md`.

If your schedule permits a focused review before `tripadi-v1.0`, I would welcome written notes on any rule-ordering, visibility/opacity, or corpus context discrepancies, which I will record with attribution in `docs/TRIPADI_REVIEW_YYYY-MM.md`.

## 3. Follow-Up (~2 Weeks)

**Subject:** Re: [Original Subject]

Following up briefly on the `docs/TRIPADI_REVIEW_PACKET.md` review request for the Tripādī sandhi engine (`tripadi-v0.91` baseline). No problem at all if outside your current bandwidth—a brief note either way is helpful.