"""Youth housing: 청년월세지원 and 청년 버팀목 전세자금대출."""
from __future__ import annotations

from datetime import date

from ..household import Household, Tenure
from ..params import Params
from ..result import Result, all_passed
from . import program


def _median(p: Params, size: int) -> int:
    return p.by_size("median_income.monthly", size)


@program("youth_rent")
def youth_rent(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("youth_rent", "청년월세지원", "Youth rent support", eligible=False,
               apply_ko="복지로 (접수 기간은 공고 확인)", apply_en="Bokjiro (check the notice for the application window)")
    age = hh.applicant.age(on)
    r.check(f"만 {p('youth_rent.age_min')}~{p('youth_rent.age_max')}세", "Age 19–34",
            p("youth_rent.age_min") <= age <= p("youth_rent.age_max"))
    r.check("부모와 따로 거주", "Lives apart from parents", not hh.lives_with_parents)
    r.check("무주택", "No home owned", not hh.homeowner)
    r.check("월세 계약", "Monthly-rent lease", hh.tenure == Tenure.MONTHLY_RENT and hh.monthly_rent > 0)
    lim = _median(p, hh.size) * p("youth_rent.own_household_pct")
    r.check("청년가구 소득 기준 이하", "Youth household income within limit", hh.monthly_income <= lim)
    if hh.parents_household_size and hh.parents_household_income is not None:
        plim = _median(p, hh.parents_household_size) * p("youth_rent.parents_household_pct")
        r.check("원가구(부모) 소득 기준 이하", "Parents' household income within limit",
                hh.parents_household_income <= plim)
    else:
        r.check("원가구(부모) 소득 기준 (정보 없음)", "Parents' household income (not given)", None)
    r.check("보증금 기준 이하", "Deposit within limit", hh.deposit <= p("youth_rent.max_deposit"))
    r.check("월세 기준 이하", "Rent within limit", hh.monthly_rent <= p("youth_rent.max_rent"))
    r.check("재산 기준 이하", "Assets within limit", hh.assets.net <= p("youth_rent.max_assets"))
    r.eligible = all_passed(r.checks)
    if r.eligible is not False:
        r.monthly = min(p("youth_rent.monthly_support"), hh.monthly_rent)
        r.note(f"최대 {p('youth_rent.months')}개월 지원합니다.",
               f"Paid for up to {p('youth_rent.months')} months.")
    r.params_used = list(p.used.values())
    return r


@program("youth_jeonse_loan")
def youth_jeonse_loan(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("youth_jeonse_loan", "청년 버팀목 전세자금대출", "Youth Beotimmok jeonse loan", eligible=False,
               apply_ko="기금e든든 또는 취급 은행", apply_en="Housing fund portal (enhuf.molit.go.kr) or a lending bank")
    age = hh.applicant.age(on)
    r.check("만 19~34세", "Age 19–34", p("youth_jeonse_loan.age_min") <= age <= p("youth_jeonse_loan.age_max"))
    r.check("무주택", "No home owned", not hh.homeowner)
    newly = hh.married_years is not None and hh.married_years <= 7
    cap = p("youth_jeonse_loan.max_income_annual_newlywed" if newly else "youth_jeonse_loan.max_income_annual")
    r.check("연소득 기준 이하", "Annual income within limit", hh.monthly_income * 12 <= cap)
    r.check("순자산 기준 이하", "Net assets within limit", hh.assets.net <= p("youth_jeonse_loan.max_net_assets"))
    r.check("보증금 3억 원 이하", "Deposit within limit",
            0 < hh.deposit <= p("youth_jeonse_loan.max_deposit"))
    area = hh.home_area_m2
    r.check("전용 85㎡ 이하", "Home of 85㎡ or less",
            None if area is None else area <= p("youth_jeonse_loan.max_area_m2"))
    r.eligible = all_passed(r.checks)
    if r.eligible is not False:
        r.loan_limit = int(min(p("youth_jeonse_loan.max_loan"), hh.deposit * p("youth_jeonse_loan.loan_to_deposit")))
        r.note("대출 전에 전세사기 위험(전세가율, 선순위 채권)을 꼭 확인하세요.",
               "Check the home for jeonse-fraud risk (deposit ratio, prior claims) before borrowing.")
    r.params_used = list(p.used.values())
    return r
