from datetime import date

from kbenefits import Assets, Household, Person, Region, Tenure, evaluate

ON = date(2026, 12, 5)


def by_id(results):
    return {r.program: r for r in results}


def family(**kw):
    members = [Person(date(1992, 4, 1), "self", earned_income=3_500_000),
               Person(date(1993, 6, 1), "spouse"),
               Person(date(2026, 3, 15), "child", birth_order=2),
               Person(date(2022, 1, 10), "child", birth_order=1)]
    return Household(members=members, tenure=Tenure.JEONSE, deposit=250_000_000,
                     assets=Assets(housing=250_000_000, financial=20_000_000, debt=150_000_000), **kw)


def test_parent_benefit_age0():
    r = by_id(evaluate(family(), on=ON, only={"parent_benefit"}))["parent_benefit"]
    assert r.eligible and r.monthly == 1_000_000


def test_parent_benefit_age1_after_first_birthday():
    r = by_id(evaluate(family(), on=date(2027, 4, 1), year=2026, only={"parent_benefit"}))["parent_benefit"]
    assert r.monthly == 500_000


def test_child_allowance_two_children_capital_area():
    r = by_id(evaluate(family(), on=ON, only={"child_allowance"}))["child_allowance"]
    assert r.monthly == 200_000


def test_child_allowance_regional_topup_is_flagged_unverified():
    r = by_id(evaluate(family(region=Region.OTHER), on=ON, only={"child_allowance"}))["child_allowance"]
    assert r.monthly == 2 * 105_000
    assert any(p.path.endswith("topup_non_capital") for p in r.unverified_params)


def test_first_meeting_second_child():
    r = by_id(evaluate(family(), on=ON, only={"first_meeting_voucher"}))["first_meeting_voucher"]
    assert r.once == 3_000_000


def young_renter(**kw):
    base = dict(members=[Person(date(1999, 5, 1), "self", earned_income=1_500_000)],
                tenure=Tenure.MONTHLY_RENT, deposit=10_000_000, monthly_rent=500_000,
                parents_household_size=4, parents_household_income=5_500_000,
                assets=Assets(financial=8_000_000), home_area_m2=24)
    base.update(kw)
    return Household(**base)


def test_youth_rent_eligible():
    r = by_id(evaluate(young_renter(), on=ON, only={"youth_rent"}))["youth_rent"]
    assert r.eligible is True and r.monthly == 200_000


def test_youth_rent_parents_income_too_high():
    r = by_id(evaluate(young_renter(parents_household_income=7_000_000), on=ON, only={"youth_rent"}))["youth_rent"]
    assert r.eligible is False


def test_youth_rent_unknown_parents_is_maybe():
    r = by_id(evaluate(young_renter(parents_household_income=None), on=ON, only={"youth_rent"}))["youth_rent"]
    assert r.eligible is None


def test_youth_rent_own_income_over_60pct():
    r = by_id(evaluate(young_renter(members=[Person(date(1999, 5, 1), earned_income=1_600_000)]),
                       on=ON, only={"youth_rent"}))["youth_rent"]
    assert r.eligible is False  # 60% of 2,564,238 = 1,538,543


def test_youth_jeonse_loan_limit():
    hh = young_renter(tenure=Tenure.JEONSE, deposit=120_000_000, monthly_rent=0)
    r = by_id(evaluate(hh, on=ON, only={"youth_jeonse_loan"}))["youth_jeonse_loan"]
    assert r.eligible is True and r.loan_limit == 96_000_000


def test_youth_jeonse_loan_cap():
    hh = young_renter(tenure=Tenure.JEONSE, deposit=250_000_000, monthly_rent=0)
    r = by_id(evaluate(hh, on=ON, only={"youth_jeonse_loan"}))["youth_jeonse_loan"]
    assert r.loan_limit == 150_000_000


def test_too_old_for_youth_programmes():
    hh = young_renter(members=[Person(date(1988, 1, 1), earned_income=1_500_000)])
    res = by_id(evaluate(hh, on=ON, only={"youth_rent", "youth_jeonse_loan"}))
    assert res["youth_rent"].eligible is False and res["youth_jeonse_loan"].eligible is False
