"""에너지바우처 (energy voucher) — depends on NBLS status computed earlier."""
from __future__ import annotations

from datetime import date

from ..household import Disability, Fuel, Household
from ..params import Params
from ..result import Result, all_passed
from . import program


def _vulnerable_member(hh: Household, on: date, young: int) -> bool:
    for m in hh.members:
        age = m.age(on)
        if age >= 65 or age < young or m.disability != Disability.NONE or m.pregnant \
                or m.rare_or_intractable_illness:
            return True
    return hh.single_parent


@program("energy_voucher")
def energy_voucher(hh: Household, p: Params, on: date, ctx: dict) -> Result:
    r = Result("energy_voucher", "에너지바우처", "Energy voucher", eligible=False,
               apply_ko=f"주민센터 또는 복지로 ({p('energy_voucher.apply_deadline')}까지)",
               apply_en=f"Community centre or Bokjiro (by {p('energy_voucher.apply_deadline')})")
    status = ctx.get("_nbls_status")   # None when the NBLS calculation could not run
    benefit = None if status is None else bool(status & {"livelihood", "medical", "housing", "education"})
    r.check("생계·의료·주거·교육급여 수급 가구", "Receives livelihood, medical, housing or education benefit",
            benefit)
    r.check("노인·영유아·장애인·임산부·질환자·한부모 등 세대원",
            "A member who is older, a young child, disabled, pregnant, seriously ill, or a single parent",
            _vulnerable_member(hh, on, p("energy_voucher.young_child_age_under")))
    r.eligible = all_passed(r.checks)
    if r.eligible is False:
        r.params_used = list(p.used.values())
        return r
    summer_only = bool(hh.receives & {"briquette_coupon", "emergency_winter_fuel"})
    if summer_only:
        table = p("energy_voucher.summer_only_by_size")
        amount = table.get(str(hh.size))
        r.annual = amount or 0
        r.note("연탄쿠폰·긴급복지 동절기 연료비를 받으면 여름분만 지원됩니다.",
               "With a briquette coupon or emergency winter fuel aid, only the summer part is paid.")
        if amount is None:
            r.eligible = None
            r.note("이 세대 규모의 여름분 금액은 확인되지 않았습니다.",
                   "The summer-only amount for this household size has not been confirmed.")
    else:
        r.annual = p.by_size("energy_voucher.annual_by_size", hh.size)
        if hh.heating_fuel == Fuel.KEROSENE_LPG:
            r.annual += p("energy_voucher.kerosene_lpg_extra")
            r.note("등유·LPG 가구 추가 지원이 포함되었습니다.", "Includes the kerosene/LPG top-up.")
    r.params_used = list(p.used.values())
    return r
