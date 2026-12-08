from backend.engine.samasa.analyze import analyze_samasa


def test_analyze_nilotpalam_finds_karmadharaya():
    results = analyze_samasa("nīlotpalam")
    assert results, "expected at least one candidate"
    assert any(r.samasa_type == "karmadharaya" for r in results)
    assert results[0].samasa_type == "karmadharaya"


def test_analyze_empty_returns_empty():
    assert analyze_samasa("") == []
    assert analyze_samasa("   ") == []


def test_analyze_short_input_returns_empty():
    assert analyze_samasa("a") == []


def test_analyze_results_ranked_by_confidence():
    results = analyze_samasa("nīlotpalam")
    if len(results) > 1:
        confidences = [r.confidence for r in results]
        assert confidences == sorted(confidences, reverse=True)
