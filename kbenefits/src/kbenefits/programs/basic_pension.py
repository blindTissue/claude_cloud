"""기초연금 (Basic Pension) for people aged 65+.

소득인정액 here follows the Basic Pension rules, which differ from NBLS: earned income has
a fixed monthly deduction and 30% further deduction; property above a regional basic
deduction (and financial assets above a fixed deduction) is converted at 4% a year.

Not modelled: the National Pension linkage reduction (국민연금 연계감액), luxury-car and
membership rules, and gifts or property disposed of in recent years.
"""
from __future__ import annotations

from datetime import date

from ..household import Household, Person, Region
from ..params import Params
from ..result import Result, all_passed
from . import program


def property_tier(hh: Household) -> str:
    if hh.rural:
        return "rural"
    if hh.region in (Region.SEOUL, Region.METRO_CITY, Region.INCHEON) or hh.special_city:
        return "metro"
    return "city"


def recognised_income(hh: Household, p: Params, people: list[Person], prefix: str = "basic_pension") -> int:
    """Monthly 소득인정액 for an older person or couple under Basic Pension rules."""
    ded = p("basic_pension.earned_deduction")
    rate = p("basic_pension.earned_rate_counted")
    income = 0.0
    for m in people:
        income += max(0, m.earned_income - ded) * rate
        income += m.business_income + m.property_income + m.public_pension + m.other_income
    a = hh.assets
    yearly = p("basic_pension.property_rate_annual")
    prop = max(0, a.housing + a.general + a.car - p("basic_pension.basic_property_deduction")[property_tier(hh)] - a.debt)
    fin = max(0, a.financial - p("basic_pension.financial_deduction"))
    income += (prop + fin) * yearly / 12
    return int(income)


@program("basic_pension")
def basic_pension(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("basic_pension", "기초연금", "Basic Pension", eligible=False,
               apply_ko="주민센터, 국민연금공단 지사, 또는 복지로 (만 65세 생일 한 달 전부터)",
               apply_en="Community centre, National Pension Service branch, or Bokjiro (from a month before turning 65)")
    elders = [m for m in hh.members if m.relation in ("self", "spouse") and m.age(on) >= p("basic_pension.min_age")]
    couple_members = [m for m in hh.members if m.relation in ("self", "spouse")]
    r.check("만 65세 이상", "Aged 65+", bool(elders))
    if not elders:
        r.params_used = list(p.used.values())
        return r
    r.check("공무원·군인·사학연금 등 직역연금 수급자가 아님", "Not receiving an occupational (civil service etc.) pension",
            not any(m.receives_occupational_pension for m in couple_members))
    is_couple = len(couple_members) >= 2
    threshold = p("basic_pension.threshold_couple" if is_couple else "basic_pension.threshold_single")
    ri = recognised_income(hh, p, couple_members)
    r.check(f"소득인정액 {ri:,}원 ≤ 선정기준액 {threshold:,}원",
            f"Recognised income ₩{ri:,} ≤ threshold ₩{threshold:,}", ri <= threshold)
    r.eligible = all_passed(r.checks)
    if r.eligible:
        std = p("basic_pension.standard_amount")
        n = len(elders)
        each = std * (1 - p("basic_pension.couple_reduction")) if is_couple and n == 2 else std
        total = each * n
        # income-reversal prevention: income + pension must not exceed the threshold
        if ri + total > threshold:
            total = max(threshold - ri, std * p("basic_pension.floor_rate") * n)
            r.note("소득역전 방지를 위해 감액되었습니다.", "Reduced so that income plus pension stays within the threshold.")
        r.monthly = int(total)
        if is_couple and n == 2:
            r.note("부부가 함께 받으면 각각 20% 감액됩니다.", "When both spouses receive it, each amount is cut by 20%.")
        r.note("국민연금을 많이 받는 경우 연계감액이 있을 수 있습니다 (미반영).",
               "Large National Pension payments can reduce it further (not modelled).")
    r.params_used = list(p.used.values())
    return r
