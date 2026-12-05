"""장애인연금 (Disability Pension) basic benefit for adults aged 18-64 with severe disability.

Its 소득인정액 method is close to Basic Pension's; this module reuses that calculation and
marks the result as approximate. The additional benefit (부가급여) depends on age and NBLS
status and is only noted.
"""
from __future__ import annotations

from datetime import date

from ..household import Disability, Household
from ..params import Params
from ..result import Result, all_passed
from . import program
from .basic_pension import recognised_income


@program("disability_pension")
def disability_pension(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("disability_pension", "장애인연금", "Disability Pension", eligible=False,
               apply_ko="주민센터 또는 복지로", apply_en="Community centre or Bokjiro")
    people = [m for m in hh.members if m.relation in ("self", "spouse")]
    claimants = [m for m in people if m.disability == Disability.SEVERE
                 and p("disability_pension.min_age") <= m.age(on) < 65]
    r.check("만 18~64세 중증장애인", "Aged 18–64 with a severe disability", bool(claimants))
    if not claimants:
        r.params_used = list(p.used.values())
        return r
    couple = len(people) >= 2
    threshold = p("disability_pension.threshold_couple" if couple else "disability_pension.threshold_single")
    ri = recognised_income(hh, p, people)
    r.check(f"소득인정액 약 {ri:,}원 ≤ {threshold:,}원", f"Recognised income about ₩{ri:,} ≤ ₩{threshold:,}",
            ri <= threshold)
    r.eligible = all_passed(r.checks)
    if r.eligible:
        base = p("disability_pension.basic_benefit")
        r.monthly = int(base * (0.8 if couple and len(claimants) == 2 else 1) * len(claimants))
        r.note(f"부가급여를 더하면 최대 월 {p('disability_pension.max_with_additional'):,}원까지 받을 수 있습니다.",
               f"With the additional benefit, up to ₩{p('disability_pension.max_with_additional'):,} a month.")
        r.note("소득인정액은 기초연금 방식으로 근사했습니다.", "Recognised income is approximated with the Basic Pension method.")
    r.params_used = list(p.used.values())
    return r
