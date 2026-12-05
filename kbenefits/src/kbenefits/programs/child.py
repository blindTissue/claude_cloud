"""Child and birth support: 부모급여, 아동수당, 첫만남이용권."""
from __future__ import annotations

from datetime import date

from ..household import Household, Region
from ..params import Params
from ..result import Result
from . import program


@program("parent_benefit")
def parent_benefit(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("parent_benefit", "부모급여", "Parent benefit", eligible=False,
               apply_ko="출생신고 때 '행복출산 원스톱 서비스' 또는 복지로",
               apply_en="'Happy Birth One-Stop Service' at birth registration, or Bokjiro")
    total = 0
    for c in hh.children():
        m = c.age_months(on)
        if 0 <= m < 12:
            total += p("child.parent_benefit_age0")
        elif 12 <= m < 24:
            total += p("child.parent_benefit_age1")
    r.check("만 2세 미만 자녀", "Child under 2", total > 0)
    r.eligible = total > 0
    r.monthly = total
    if total:
        r.note("어린이집을 이용하면 보육료를 뺀 차액만 현금으로 받습니다.",
               "With daycare, only the difference after the childcare fee is paid in cash.")
        days = p("child.apply_within_days")
        r.note(f"출생 후 {days}일 안에 신청해야 출생월부터 받습니다.",
               f"Apply within {days} days of birth to be paid from the birth month.")
    r.params_used = list(p.used.values())
    return r


@program("child_allowance")
def child_allowance(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("child_allowance", "아동수당", "Child allowance", eligible=False,
               apply_ko="복지로 또는 주민센터", apply_en="Bokjiro or the community centre")
    limit = p("child.child_allowance_max_months")
    per = p("child.child_allowance")
    if hh.population_decline_area:
        per += p("child.child_allowance_topup_decline_area")
    elif not hh.region.capital_area:
        per += p("child.child_allowance_topup_non_capital")
    n = sum(1 for c in hh.children() if 0 <= c.age_months(on) <= limit)
    r.check(f"{limit}개월 이하 자녀", f"Child aged {limit} months or less", n > 0)
    r.eligible = n > 0
    r.monthly = per * n
    r.params_used = list(p.used.values())
    return r


@program("first_meeting_voucher")
def first_meeting_voucher(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    """One-off voucher for children born within the last year (usable for 2 years)."""
    r = Result("first_meeting_voucher", "첫만남이용권", "First-meeting voucher", eligible=False,
               apply_ko="출생신고 때 함께 신청, 국민행복카드로 지급",
               apply_en="Apply with birth registration; paid to the National Happiness Card")
    total = 0
    for c in hh.children():
        if 0 <= c.age_months(on) < 12:
            order = c.birth_order or 1
            total += p("child.first_meeting_first") if order == 1 else p("child.first_meeting_later")
    r.check("최근 1년 안에 태어난 자녀", "Child born within the last year", total > 0)
    r.eligible = total > 0
    r.once = total
    if total:
        r.note("출생일로부터 2년 안에 사용해야 합니다.", "Must be used within 2 years of birth.")
    r.params_used = list(p.used.values())
    return r
