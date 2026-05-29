from __future__ import annotations

from .synthetic_generator import generate_synthetic_pm_universe


def generate_validation_cases(mode: str = "smoke") -> dict:
    """Generate validation truth by delegating to the deterministic synthetic universe."""
    return generate_synthetic_pm_universe(mode=mode)

