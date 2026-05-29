# Benchmark Spec

Smoke benchmarks load questions from `tests/test_questions/smoke_questions.csv`, run `ask_pm_tower`, and report evidence coverage, verdict, elapsed time, missing required evidence, citation accuracy, and unsupported claim count.

Run:

```powershell
python -m py_backend.benchmark --mode smoke
```

