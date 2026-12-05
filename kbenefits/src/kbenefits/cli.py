"""Command line: ``kbenefits household.json [--date YYYY-MM-DD] [--lang ko|en] [--json]``.

The household JSON mirrors :class:`kbenefits.household.Household`; see ``examples/``.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from .engine import evaluate, summary
from .household import Assets, Disability, Fuel, Household, Person, Region, Tenure


def household_from_dict(d: dict) -> Household:
    members = []
    for m in d["members"]:
        m = dict(m)
        m["birth"] = date.fromisoformat(m["birth"])
        if "disability" in m:
            m["disability"] = Disability(m["disability"])
        members.append(Person(**m))
    kw = {k: v for k, v in d.items() if k != "members"}
    if "region" in kw:
        kw["region"] = Region(kw["region"])
    if "tenure" in kw:
        kw["tenure"] = Tenure(kw["tenure"])
    if "heating_fuel" in kw:
        kw["heating_fuel"] = Fuel(kw["heating_fuel"])
    if "assets" in kw:
        kw["assets"] = Assets(**kw["assets"])
    if "receives" in kw:
        kw["receives"] = set(kw["receives"])
    if kw.get("nbls_status") is not None:
        kw["nbls_status"] = set(kw["nbls_status"])
    return Household(members=members, **kw)


def won(v: int) -> str:
    return f"{v:,}원"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kbenefits", description=__doc__)
    ap.add_argument("household", help="household JSON file, or - for stdin")
    ap.add_argument("--date", help="reference date (default today)")
    ap.add_argument("--lang", choices=["ko", "en"], default="ko")
    ap.add_argument("--json", action="store_true", help="print machine-readable results")
    a = ap.parse_args(argv)
    raw = sys.stdin.read() if a.household == "-" else open(a.household, encoding="utf-8").read()
    hh = household_from_dict(json.loads(raw))
    on = date.fromisoformat(a.date) if a.date else date.today()
    results = evaluate(hh, on=on)
    if a.json:
        print(json.dumps({"date": on.isoformat(), "summary": summary(results),
                          "results": [r.to_dict() for r in results]}, ensure_ascii=False, indent=2))
        return 0
    ko = a.lang == "ko"
    mark = {True: "●", None: "?", False: "·"}
    for r in sorted(results, key=lambda r: (r.eligible is not True, r.eligible is not None, -r.yearly_value)):
        amt = []
        if r.monthly:
            amt.append(("월 " if ko else "") + won(r.monthly) + ("" if ko else "/mo"))
        if r.annual:
            amt.append(("연 " if ko else "") + won(r.annual) + ("" if ko else "/yr"))
        if r.once:
            amt.append(("1회 " if ko else "once ") + won(r.once))
        if r.loan_limit:
            amt.append(("대출 한도 " if ko else "loan up to ") + won(r.loan_limit))
        print(f"{mark[r.eligible]} {r.name_ko if ko else r.name_en:<28} {'  '.join(amt) if r.eligible is not False else ''}")
        if r.eligible is not False:
            for c in r.checks:
                if c.passed is None:
                    print(f"    ? {c.label_ko if ko else c.label_en}")
            for n in (r.notes_ko if ko else r.notes_en):
                print(f"    - {n}")
            if r.unverified_params:
                print("    ! " + ("미확인 기준값 포함: " if ko else "uses unverified parameters: ")
                      + ", ".join(p.path for p in r.unverified_params))
    s = summary(results)
    print()
    print(("받을 수 있는 현금·바우처 (1년 환산): " if ko else "Cash and vouchers, yearly value: ") + won(s["yearly_value"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
