"""National Basic Livelihood Security (국민기초생활보장).

Computes 소득인정액 (recognised income = evaluated income + income-converted assets) and
from it the four benefits — livelihood (생계), medical (의료), housing (주거),
education (교육) — plus 차상위 (near-poor) status, which other programmes use.

Simplifications (documented so results can be read correctly):
- Basic asset deduction and debt are subtracted from housing assets first, then general
  assets, then financial assets.
- Cars are converted at 100% a month, or at the general-property rate when
  ``Assets.car_low_value`` is set (under 2,000cc and 10+ years old or worth under ₩5M).
  Disability and livelihood-use car exemptions are not modelled.
- The family-support-obligor (부양의무자) rule is reduced to one flag on the household
  (``receives`` containing ``"high_income_obligor"``).
"""
from __future__ import annotations

from datetime import date

from ..household import Disability, Household, Region, Tenure
from ..params import Params
from ..result import Result
from . import program

BENEFITS = ("livelihood", "medical", "housing", "education")
NAMES = {
    "livelihood": ("생계급여", "Livelihood benefit"),
    "medical": ("의료급여", "Medical benefit"),
    "housing": ("주거급여", "Housing benefit"),
    "education": ("교육급여", "Education benefit"),
}


def asset_tier(region: Region) -> str:
    """Tier for the basic asset deduction."""
    if region == Region.SEOUL:
        return "seoul"
    if region in (Region.GYEONGGI, Region.INCHEON):
        return "gyeonggi"
    if region == Region.METRO_CITY:
        return "metro"
    return "other"


def housing_tier(region: Region) -> str:
    """급지 for the housing benefit's standard rent."""
    return {Region.SEOUL: "1", Region.GYEONGGI: "2", Region.INCHEON: "2",
            Region.METRO_CITY: "3"}.get(region, "4")


def public_transfers(ctx: dict) -> int:
    """Basic Pension and the Disability Pension basic benefit count as income for NBLS."""
    total = 0
    for pid in ("basic_pension", "disability_pension"):
        r = ctx.get(pid)
        if r is not None and r.eligible:
            total += r.monthly
    return total


def evaluated_income(hh: Household, p: Params, on: date, ctx: dict | None = None) -> int:
    """소득평가액: earned and business income after deductions, plus other income."""
    total = public_transfers(ctx or {})
    rate = p("nbls.earned_deduction_rate")
    for m in hh.members:
        earned = m.earned_income + m.business_income
        flat = 0
        age = m.age(on)
        if p.has("nbls.youth_deduction_flat") and 19 <= age <= p("nbls.youth_deduction_age_max"):
            flat = p("nbls.youth_deduction_flat")
        elif (age >= 65 or m.disability != Disability.NONE) and p.has("nbls.elder_disabled_deduction_flat"):
            flat = p("nbls.elder_disabled_deduction_flat")
        earned_after = max(0, earned - flat) * (1 - rate)
        total += earned_after + m.property_income + m.public_pension + m.other_income
    return int(total)


def converted_assets(hh: Household, p: Params, purpose: str) -> int:
    """재산의 소득환산액 (monthly). ``purpose`` is 'livelihood' (생계·의료) or 'housing' (주거·교육)."""
    tier = asset_tier(hh.region)
    a = hh.assets
    deduction = p(f"nbls.basic_asset_deduction.{purpose}.{tier}") + a.debt
    housing_cap = p(f"nbls.housing_asset_cap.{tier}")
    housing = min(a.housing, housing_cap)
    excess_housing = max(0, a.housing - housing_cap)
    general = a.general + excess_housing
    financial = max(0, a.financial - p("nbls.financial_deduction"))

    def take(amount: int) -> int:
        nonlocal deduction
        used = min(amount, deduction)
        deduction -= used
        return amount - used

    housing = take(housing)
    general = take(general)
    financial = take(financial)
    monthly = (housing * p("nbls.rate_housing") + general * p("nbls.rate_general")
               + financial * p("nbls.rate_financial")
               + a.car * (p("nbls.rate_general") if a.car_low_value else p("nbls.rate_car")))
    return int(monthly)


def recognised_income(hh: Household, p: Params, on: date, purpose: str, ctx: dict | None = None) -> int:
    return evaluated_income(hh, p, on, ctx) + converted_assets(hh, p, purpose)


def school_level(age: int) -> str | None:
    if 7 <= age <= 12:
        return "elementary"
    if 13 <= age <= 15:
        return "middle"
    if 16 <= age <= 18:
        return "high"
    return None


@program("nbls")
def nbls(hh: Household, p: Params, on: date, ctx: dict) -> list[Result]:
    median = p.by_size("median_income.monthly", hh.size)
    ri_l = recognised_income(hh, p, on, "livelihood", ctx)
    ri_h = recognised_income(hh, p, on, "housing", ctx)
    status: set[str] = set()
    out: list[Result] = []
    obligor_blocks = "high_income_obligor" in hh.receives

    for b in BENEFITS:
        ko, en = NAMES[b]
        r = Result(f"nbls_{b}", ko, en, eligible=False,
                   apply_ko="주민센터 (읍·면·동 행정복지센터) 또는 복지로",
                   apply_en="Community centre or Bokjiro")
        pct = p(f"nbls.threshold_pct.{b}")
        ri = ri_l if b in ("livelihood", "medical") else ri_h
        limit = median * pct
        r.check(f"소득인정액 {int(ri):,}원 ≤ 기준 {int(limit):,}원 (중위 {int(pct*100)}%)",
                f"Recognised income ₩{int(ri):,} ≤ ₩{int(limit):,} ({int(pct*100)}% of median)",
                ri <= limit)
        if b in ("livelihood", "medical"):
            r.check("고소득·고재산 부양의무자 없음", "No high-income or high-asset family obligor",
                    not obligor_blocks)
        eligible = all(c.passed for c in r.checks)
        if b == "housing":
            if hh.tenure == Tenure.OWN:
                r.note("자가 가구는 집수리(수선유지급여)를 지원받습니다.",
                       "Homeowners get home repairs (maintenance benefit) instead of rent.")
            elif eligible and hh.tenure in (Tenure.MONTHLY_RENT, Tenure.JEONSE):
                std = p(f"nbls.housing_standard_rent.{housing_tier(hh.region)}")
                std_rent = std[str(min(max(hh.size, 1), max(int(k) for k in std)))]
                actual = hh.monthly_rent + hh.deposit * p("nbls.deposit_to_rent_rate")
                benefit = min(actual, std_rent)
                livelihood_line = median * p("nbls.threshold_pct.livelihood")
                if ri > livelihood_line:
                    benefit -= (ri - livelihood_line) * p("nbls.housing_self_burden_rate")
                r.monthly = max(0, int(benefit))
                r.note(f"기준임대료 {std_rent:,}원 안에서 실제 임차료를 지원합니다.",
                       f"Pays actual rent up to the standard rent of ₩{std_rent:,}.")
        if b == "livelihood" and eligible:
            r.monthly = max(0, int(limit - ri))
            if public_transfers(ctx):
                r.note("기초연금·장애인연금은 소득으로 계산되어 생계급여가 그만큼 줄어듭니다.",
                       "Basic Pension and Disability Pension count as income, so the livelihood benefit is reduced by the same amount.")
        if b == "education" and eligible:
            amt = 0
            for m in hh.members:
                lvl = school_level(m.age(on))
                if lvl and p.has(f"nbls.education_annual.{lvl}"):
                    amt += p(f"nbls.education_annual.{lvl}")
            r.annual = amt
            if not amt:
                eligible = False
                r.check("초·중·고 학생 자녀", "A school-age child", False)
        r.eligible = eligible
        if eligible:
            status.add(b)
        r.params_used = list(p.used.values())
        out.append(r)

    near = Result("nbls_near_poor", "차상위계층", "Near-poor (차상위) status", eligible=False,
                  apply_ko="주민센터에서 차상위계층 확인서 신청", apply_en="Ask the community centre for a near-poor certificate")
    near_line = median * p("nbls.threshold_pct.near_poor")
    near.check(f"소득인정액 ≤ 중위 {int(p('nbls.threshold_pct.near_poor')*100)}%",
               "Recognised income ≤ near-poor line", ri_h <= near_line)
    near.eligible = ri_h <= near_line and not (status & {"livelihood", "medical"})
    if near.eligible:
        status.add("near_poor")
        near.note("전기·가스요금 할인, 통신비 감면 등 여러 할인의 기준이 됩니다.",
                  "Unlocks utility, gas and phone-bill discounts among others.")
    near.params_used = list(p.used.values())
    out.append(near)

    if "_nbls_status" not in ctx:
        ctx["_nbls_status"] = status
    ctx["_recognised_income"] = {"livelihood": ri_l, "housing": ri_h}
    return out
