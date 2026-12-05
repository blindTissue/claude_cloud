"""JSON bridge used by the browser calculator (runs under Pyodide) and other front ends."""
from __future__ import annotations

import json
from datetime import date

from .cli import household_from_dict
from .engine import evaluate, summary
from .params import ParameterError, load


LATEST_YEAR = 2026


def evaluate_json(household_json: str, on: str | None = None) -> str:
    """Evaluate a household given as JSON; return results as JSON.

    Errors in the input come back as ``{"error": "..."}`` instead of raising, so a web page
    can show them next to the form.
    """
    try:
        hh = household_from_dict(json.loads(household_json))
        day = date.fromisoformat(on) if on else date.today()
        year = day.year
        try:
            load(year)
        except ParameterError:
            year = LATEST_YEAR   # rules for a newer year not encoded yet: use the latest we have
        results = evaluate(hh, on=day, year=year)
    except (KeyError, ValueError, TypeError) as e:
        return json.dumps({"error": f"{type(e).__name__}: {e}"}, ensure_ascii=False)
    return json.dumps({"date": day.isoformat(), "rules_year": year, "summary": summary(results),
                       "results": [r.to_dict() for r in results]}, ensure_ascii=False)
