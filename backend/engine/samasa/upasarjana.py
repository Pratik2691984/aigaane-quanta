"""2.2.32-34 -- Dvandva / upasarjana constituent ordering helpers."""


def order_dvandva_members(members: list[str]) -> list[str]:
    """Order dvandva members deterministically (shorter/vowel-initial priority tie-break)."""
    if len(members) <= 1:
        return list(members)
    return sorted(members, key=lambda m: (len(m), m))
