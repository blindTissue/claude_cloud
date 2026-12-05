"""Run every registered programme on a household."""
from __future__ import annotations

from datetime import date
from typing import Optional

from . import params as params_mod
from .household import Household
from .params import ParameterError
from .programs import REGISTRY, load_all
from .result import Result


def evaluate(hh: Household, on: Optional[date] = None, year: Optional[int] = None,
             only: Optional[set[str]] = None) -> list[Result]:
    """Evaluate all programmes for ``hh`` as of ``on`` (default today).

    Returns results in registration order. A programme whose parameters are not yet known
    for the year returns an ``eligible=None`` result with a note rather than raising.
    """
    load_all()
    on = on or date.today()
    base = params_mod.load(year or on.year)
    ctx: dict = {}
    if hh.nbls_status is not None:
        ctx["_nbls_status"] = set(hh.nbls_status)
    out: list[Result] = []
    for pid, fn in REGISTRY:
        # Every programme runs so later ones can use earlier results; ``only`` filters output.
        p = base.fork()
        try:
            res = fn(hh, p, on, ctx)
        except ParameterError as e:
            res = Result(pid, pid, pid, eligible=None)
            res.note(f"이 연도의 기준값이 아직 없습니다: {e}", f"Parameters not available: {e}")
        results = res if isinstance(res, list) else [res]
        for r in results:
            ctx[r.program] = r
            if not only or r.program in only:
                out.append(r)
    return out


def summary(results: list[Result]) -> dict:
    eligible = [r for r in results if r.eligible]
    maybe = [r for r in results if r.eligible is None]
    return {
        "eligible": [r.program for r in eligible],
        "maybe": [r.program for r in maybe],
        "monthly_total": sum(r.monthly for r in eligible),
        "yearly_value": sum(r.yearly_value for r in eligible),
        "loan_limits": {r.program: r.loan_limit for r in eligible if r.loan_limit},
    }
