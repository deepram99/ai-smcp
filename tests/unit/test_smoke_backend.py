from py_backend.synthetic_generator import generate_synthetic_pm_universe
from py_backend.retrieval_core import build_indexes, retrieve


def test_smoke_generation_and_retrieval():
    report = generate_synthetic_pm_universe("smoke")
    assert report["tables"]["projects"] >= 4
    build_indexes("smoke")
    results = retrieve("Why is P200 red, what changed since last week, and what decisions are needed this week?", "smoke", "restricted")
    ids = {row["id"] for row in results["fused"]}
    assert "EV-221" in ids
    assert "EV-219" in ids

