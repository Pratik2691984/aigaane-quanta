from __future__ import annotations

# Non-test golden sandhi fixtures (test-covered pairs only; NOT expert-verified).
# Per docs/TRIPADI_ACCEPTANCE.md, "Verified" requires independent scholarly review.
GOLDEN_JOINS: frozenset[str] = frozenset({
    "rāma+iva",
    "rāma+eva",
    "vidyā+ālaya",
    "deva+indra",
    "rāma+iti",
    "iti+ādi",
    "madhu+ari",
    "sadā+eka",
    "mahā+ojas",
    "a+i",
    "a+u",
})

GOLDEN_SPLITS: frozenset[str] = frozenset({
    "rāmeva::rāma+iva",
    "rāmaiva::rāma+eva",
    "vidyālaya::vidyā+ālaya",
    "devendra::deva+indra",
    "ityādi::iti+ādi",
    "madhvari::madhu+ari",
    "sadāika::sadā+eka",
    "mahaujas::mahā+ojas",
})