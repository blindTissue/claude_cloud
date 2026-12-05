"""한부모가족 아동양육비 (single-parent child-rearing allowance)."""
from __future__ import annotations

from datetime import date

from ..household import Household
from ..params import Params
from ..result import Result, all_passed
from . import program


@program("single_parent")
def single_parent(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("single_parent", "한부모가족 아동양육비", "Single-parent child allowance", eligible=False,
               apply_ko="주민센터 또는 복지로", apply_en="Community centre or Bokjiro")
    r.check("한부모 가족", "Single-parent family", hh.single_parent)
    kids = [c for c in hh.children() if c.age(on) <= p("single_parent.child_age_max")]
    r.check("18세 미만 자녀", "Child under 18", bool(kids))
    if not (hh.single_parent and kids):
        r.params_used = list(p.used.values())
        return r
    ri = ctx.get("_recognised_income", {}).get("housing")
    limit = p.by_size("median_income.monthly", hh.size) * p("single_parent.threshold_pct")
    r.check(f"소득인정액 ≤ 중위 {int(p('single_parent.threshold_pct')*100)}%",
            f"Recognised income ≤ {int(p('single_parent.threshold_pct')*100)}% of median",
            None if ri is None else ri <= limit)
    r.eligible = all_passed(r.checks)
    if r.eligible is not False:
        parent_age = hh.applicant.age(on)
        if parent_age <= p("single_parent.teen_parent_age_max"):
            r.monthly = sum(p("single_parent.teen_allowance_child_0_1") if c.age(on) <= 1
                            else p("single_parent.teen_allowance_child_2plus") for c in kids)
            r.note("청소년 한부모 아동양육비 기준을 적용했습니다.", "Teen single-parent rates applied.")
        else:
            r.monthly = p("single_parent.child_allowance") * len(kids)
        r.note("소득인정액은 기초생활보장 방식으로 근사했습니다. 추가 아동양육비는 금액이 확인되지 않아 빠져 있습니다.",
               "Recognised income is approximated with the NBLS method. The additional allowance is left out because its amount is unconfirmed.")
    r.params_used = list(p.used.values())
    return r
