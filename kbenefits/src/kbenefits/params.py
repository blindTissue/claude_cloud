"""Parameter store.

Every number a programme uses lives in ``data/<year>.json`` with its source, so that
results can be audited and updated each year without touching programme logic.

A leaf looks like::

    {"value": 2564238, "source": "https://...", "verified": true, "note": "..."}

``verified`` is true when the value was confirmed against an official notice or at least
two independent reports. Unverified values still compute, but results that depend on them
are flagged so that callers can show a warning.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any


class ParameterError(KeyError):
    pass


@dataclass(frozen=True)
class Param:
    path: str
    value: Any
    source: str
    verified: bool
    note: str = ""


class Params:
    def __init__(self, year: int, tree: dict):
        self.year = year
        self._tree = tree
        self.used: dict[str, Param] = {}

    def param(self, path: str) -> Param:
        node: Any = self._tree
        for key in path.split("."):
            if not isinstance(node, dict) or key not in node:
                raise ParameterError(f"{self.year}: no parameter '{path}'")
            node = node[key]
        if not (isinstance(node, dict) and "value" in node):
            raise ParameterError(f"{self.year}: '{path}' is a group, not a parameter")
        p = Param(path, node["value"], node.get("source", ""), bool(node.get("verified", False)),
                  node.get("note", ""))
        self.used[path] = p
        return p

    def __call__(self, path: str) -> Any:
        value = self.param(path).value
        if value is None:
            raise ParameterError(f"{self.year}: parameter '{path}' is not known yet")
        return value

    def has(self, path: str) -> bool:
        try:
            return self.param(path).value is not None
        except ParameterError:
            return False

    def by_size(self, path: str, size: int) -> Any:
        """Look up a table keyed by household size ("1".."7"), clamping to the largest key."""
        table = self(path)
        keys = sorted(int(k) for k in table)
        if size > keys[-1] and len(keys) >= 2 and path == "median_income.monthly":
            # official rule for larger households: add the last step per extra person
            step = table[str(keys[-1])] - table[str(keys[-2])]
            return table[str(keys[-1])] + step * (size - keys[-1])
        key = str(min(max(size, keys[0]), keys[-1]))
        return table[key]

    def fork(self) -> "Params":
        """A fresh view on the same tree with its own record of used parameters."""
        return Params(self.year, self._tree)


@lru_cache(maxsize=None)
def _load_tree(year: int) -> dict:
    try:
        text = resources.files("kbenefits.data").joinpath(f"{year}.json").read_text("utf-8")
    except FileNotFoundError as e:
        raise ParameterError(f"no parameter file for {year}") from e
    return json.loads(text)


def load(year: int) -> Params:
    return Params(year, _load_tree(year))
