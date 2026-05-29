from py_backend.answer_build import ask_pm_tower
from py_backend.benchmark import run_benchmark_suite
from py_backend.retrieval_core import build_indexes
from py_backend.synthetic_generator import generate_synthetic_pm_universe


def test_smoke_e2e_answer():
    generate_synthetic_pm_universe("smoke")
    build_indexes("smoke")
    response = ask_pm_tower("Why is P200 red, what changed since last week, and what decisions are needed this week?", access_role="restricted")
    assert "EV-221" in response["answer"]
    assert response["verification"]["verdict"] in {"supported", "partially_supported"}


def test_smoke_benchmark_includes_real_artifact_questions():
    generate_synthetic_pm_universe("smoke")
    build_indexes("smoke")
    metrics = run_benchmark_suite("smoke")
    question_ids = {row["question_id"] for row in metrics["results"]}
    assert {"SQ-003", "SQ-004", "SQ-005", "SQ-006", "SQ-007"}.issubset(question_ids)
    by_id = {row["question_id"]: row for row in metrics["results"]}
    for question_id in ["SQ-003", "SQ-004", "SQ-005", "SQ-006", "SQ-007"]:
        assert by_id[question_id]["verdict"] == "supported"
        assert by_id[question_id]["coverage"] == 1.0

