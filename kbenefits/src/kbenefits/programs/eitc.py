"""근로장려금 (EITC) and 자녀장려금 (child tax credit).

Annual credits based on the previous year's income. The engine approximates last year's
income as 12 x current monthly earned and business income; the official calculation uses
total wages and business income with industry ratios, and a bracketed table rather than the
smooth formula used here (differences are a few thousand won).
"""
from __future__ import annotations

from datetime import date

from ..household import Household
from ..params import Params
from ..result import Result, all_passed
from . import program


def household_type(hh: Household, p: Params, on: date) -> str:
    spouse = [m for m in hh.members if m.relation == "spouse"]
    kids = [c for c in hh.children() if c.age(on) <= p("eitc.ctc_child_age_max")]
    elders = [m for m in hh.members if m.relation == "parent" and m.age(on) >= 70]
    if spouse:
        s_income = (spouse[0].earned_income + spouse[0].business_income) * 12
        return "dual_earner" if s_income >= p("eitc.spouse_earning_threshold") else "single_earner"
    if kids or elders:
        return "single_earner"
    return "single"


def eitc_amount(income: float, sched: dict) -> float:
    if income <= 0 or income >= sched["cap"]:
        return 0.0
    if income < sched["in_end"]:
        return income * sched["max"] / sched["in_end"]
    if income < sched["flat_end"]:
        return float(sched["max"])
    return sched["max"] - (income - sched["flat_end"]) * sched["max"] / (sched["cap"] - sched["flat_end"])


def asset_factor(hh: Household, p: Params) -> float:
    gross = hh.assets.housing + hh.assets.general + hh.assets.financial + hh.assets.car
    if gross >= p("eitc.asset_cap"):
        return 0.0
    return 0.5 if gross >= p("eitc.asset_half_from") else 1.0


@program("eitc")
def eitc(hh: Household, p: Params, on: date, ctx: dict) -> list[Result]:
    htype = household_type(hh, p, on)
    income = sum(m.earned_income + m.business_income for m in hh.members if m.relation in ("self", "spouse")) * 12
    factor = asset_factor(hh, p)
    gross = hh.assets.housing + hh.assets.general + hh.assets.financial + hh.assets.car
    labels = {"single": ("단독가구", "single"), "single_earner": ("홑벌이가구", "single-earner"),
              "dual_earner": ("맞벌이가구", "dual-earner")}

    r = Result("eitc", "근로장려금", "Earned income tax credit", eligible=False,
               apply_ko="홈택스·손택스 (정기신청 5월)", apply_en="Hometax (regular application in May)")
    sched = p(f"eitc.{htype}")
    r.check(f"{labels[htype][0]} 연소득 {sched['cap']:,}원 미만", f"{labels[htype][1]} income under ₩{sched['cap']:,}",
            0 < income < sched["cap"])
    r.check(f"가구 재산 합계 {p('eitc.asset_cap'):,}원 미만 (부채 미차감)",
            f"Gross household assets under ₩{p('eitc.asset_cap'):,} (debt not deducted)", factor > 0)
    r.eligible = all_passed(r.checks)
    if r.eligible:
        r.annual = int(eitc_amount(income, sched) * factor)
        if factor < 1:
            r.note("재산이 1.7억 원 이상이라 50%만 지급됩니다.", "Assets of ₩170M or more: 50% is paid.")
        r.note("작년 소득을 월소득 × 12로 추정했습니다.", "Last year's income is estimated as monthly income × 12.")

    c = Result("ctc", "자녀장려금", "Child tax credit", eligible=False,
               apply_ko="홈택스·손택스 (근로장려금과 함께)", apply_en="Hometax (together with the EITC)")
    kids = [k for k in hh.children() if k.age(on) <= p("eitc.ctc_child_age_max")]
    c.check("18세 미만 자녀", "Child under 18", bool(kids))
    c.check(f"부부 합산 연소득 {p('eitc.ctc_cap'):,}원 미만", f"Combined income under ₩{p('eitc.ctc_cap'):,}",
            0 < income < p("eitc.ctc_cap"))
    c.check("재산 기준", "Asset limit", factor > 0)
    c.eligible = all_passed(c.checks)
    if c.eligible:
        ctype = "dual_earner" if htype == "dual_earner" else "single_earner"
        flat_end = p("eitc.ctc_flat_end")[ctype]
        hi, lo, cap = p("eitc.ctc_max_per_child"), p("eitc.ctc_min_per_child"), p("eitc.ctc_cap")
        per = hi if income < flat_end else hi - (income - flat_end) * (hi - lo) / (cap - flat_end)
        c.annual = int(per * len(kids) * factor)
    r.params_used = list(p.used.values())
    c.params_used = list(p.used.values())
    return [r, c]
