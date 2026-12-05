"""Programme registry.

Each programme is a function ``(household, params, on, ctx) -> Result | list[Result]``
registered with :func:`program`. Programmes run in registration order, and each one's
results are put in ``ctx`` under its id, so later programmes can depend on earlier ones
(for example, the energy voucher depends on National Basic Livelihood Security status).
"""
from __future__ import annotations

from typing import Callable

REGISTRY: list[tuple[str, Callable]] = []


def program(pid: str):
    def deco(fn: Callable) -> Callable:
        REGISTRY.append((pid, fn))
        return fn
    return deco


def load_all() -> None:
    # Import order is evaluation order. Pensions run before NBLS because NBLS counts them as income.
    from . import basic_pension, disability_pension, nbls, single_parent, child, eitc, energy, youth  # noqa: F401
