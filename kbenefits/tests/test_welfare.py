"""Hand-checked cases for NBLS, pensions, single-parent support and the tax credits (2026)."""
from datetime import date

import pytest

from kbenefits import Assets, Disability, Household, Person, Region, Tenure, evaluate
from kbenefits.params import load
from kbenefits.programs.energy import energy_voucher

ON = date(2026, 12, 5)


def res(hh, pid):
    return next(r for r in evaluate(hh, on=ON) if r.program == pid)


def adult(age=40, **kw):
    return Person(date(ON.year - age, 1, 1), **kw)


def renter(*members, rent=300000, deposit=0, region=Region.SEOUL, **kw):
    return Household(list(members), region=region, tenure=Tenure.MONTHLY_RENT,
                     monthly_rent=rent, deposit=deposit, **kw)


# --- National Basic Livelihood Security -------------------------------------------------

def test_no_income_gets_full_livelihood_and_rent():
    hh = renter(adult())
    assert res(hh, "nbls_livelihood").monthly == 820556          # 32% of 2,564,238
    assert res(hh, "nbls_housing").monthly == 300000             # actual rent under 369,000
    assert res(hh, "nbls_medical").eligible
    assert not res(hh, "nbls_near_poor").eligible                # already a livelihood recipient


def test_earned_income_deduction():
    hh = renter(adult(earned_income=1_000_000), rent=400000)
    assert res(hh, "nbls_livelihood").monthly == 820556 - 700000  # 30% deducted
    assert res(hh, "nbls_housing").monthly == 369000              # capped at Seoul 1-person rent


def test_youth_deduction():
    hh = renter(adult(25, earned_income=1_000_000))
    assert res(hh, "nbls_livelihood").monthly == 820556 - 280000  # (1.0M - 600k) x 0.7


def test_elderly_deduction():
    hh = renter(adult(70, earned_income=500_000), assets=Assets())
    # Basic Pension (349,700) also counts as income
    assert res(hh, "nbls_livelihood").monthly == 820556 - int(300000 * 0.7) - 349700


def test_housing_self_burden_above_livelihood_line():
    hh = renter(adult(earned_income=1_500_000), rent=400000)
    assert not res(hh, "nbls_livelihood").eligible
    assert res(hh, "nbls_housing").monthly == int(369000 - (1_050_000 - 820556.16) * 0.3)


def test_assets_disqualify():
    hh = renter(adult(), assets=Assets(general=200_000_000))
    assert not res(hh, "nbls_livelihood").eligible
    assert not res(hh, "nbls_housing").eligible


def test_small_savings_fully_deducted():
    hh = renter(adult(), assets=Assets(financial=10_000_000))
    assert res(hh, "nbls_livelihood").monthly == 820556


def test_car_counts_in_full_unless_low_value():
    car = 8_000_000
    assert not res(renter(adult(), assets=Assets(car=car)), "nbls_livelihood").eligible
    low = res(renter(adult(), assets=Assets(car=car, car_low_value=True)), "nbls_livelihood")
    assert low.eligible  # converted at the general rate (4.17% a month) instead of 100%
    assert low.monthly == 820556 - int(car * 0.0417)


def test_education_benefit_for_school_children():
    kid = Person(date(2014, 3, 1), relation="child")   # 12: elementary
    teen = Person(date(2010, 3, 1), relation="child")  # 16: high school
    hh = renter(adult(), kid, teen)
    assert res(hh, "nbls_education").annual == 502000 + 860000


def test_near_poor_band():
    # 1-person: livelihood/medical lines 820,556 / 1,025,695; near-poor line 1,282,119
    hh = renter(adult(earned_income=1_700_000))   # RI 1,190,000
    assert res(hh, "nbls_near_poor").eligible
    assert not res(hh, "nbls_medical").eligible


def test_median_for_large_household():
    assert load(2026).by_size("median_income.monthly", 8) == 9_515_150 + (9_515_150 - 8_555_952)


# --- Basic Pension ------------------------------------------------------------------------

def test_basic_pension_single():
    hh = renter(adult(70, earned_income=2_000_000), assets=Assets(financial=30_000_000))
    r = res(hh, "basic_pension")
    assert r.eligible and r.monthly == 349700


def test_basic_pension_couple_reduction():
    hh = renter(adult(70), adult(68, relation="spouse"))
    assert res(hh, "basic_pension").monthly == int(349700 * 0.8) * 2


def test_basic_pension_income_reversal():
    hh = renter(adult(70, public_pension=2_300_000))
    assert res(hh, "basic_pension").monthly == 2_470_000 - 2_300_000


def test_basic_pension_excludes_occupational_pension():
    hh = renter(adult(70, receives_occupational_pension=True))
    assert not res(hh, "basic_pension").eligible


def test_basic_pension_under_65():
    assert not res(renter(adult(64)), "basic_pension").eligible


# --- Disability Pension -------------------------------------------------------------------

def test_disability_pension():
    assert res(renter(adult(30, disability=Disability.SEVERE)), "disability_pension").monthly == 349700
    assert not res(renter(adult(30, disability=Disability.MILD)), "disability_pension").eligible


# --- Single-parent allowance --------------------------------------------------------------

def test_single_parent_allowance():
    kid = Person(date(2021, 5, 1), relation="child")
    hh = renter(adult(35, earned_income=1_500_000), kid, region=Region.OTHER, single_parent=True)
    assert res(hh, "single_parent").monthly == 230000


def test_teen_single_parent():
    baby = Person(date(2026, 1, 1), relation="child")
    hh = renter(adult(22, earned_income=1_000_000), baby, single_parent=True)
    assert res(hh, "single_parent").monthly == 400000


# --- EITC and CTC -------------------------------------------------------------------------

@pytest.mark.parametrize("monthly,expected", [
    (250_000, 1_237_500),                               # phase-in: 3M x 1.65M / 4M
    (600_000, 1_650_000),                               # flat
    (1_000_000, int(1_650_000 - 3_000_000 * 1_650_000 / 13_000_000)),  # phase-out
    (2_000_000, 0),                                     # 24M over the 22M cap
])
def test_eitc_single(monthly, expected):
    r = res(renter(adult(30, earned_income=monthly)), "eitc")
    assert r.annual == expected


def test_eitc_asset_halving():
    hh = renter(adult(30, earned_income=600_000), assets=Assets(housing=200_000_000))
    assert res(hh, "eitc").annual == 825000


def test_ctc_two_children():
    kids = [Person(date(2020, 1, 1), relation="child"), Person(date(2022, 1, 1), relation="child")]
    hh = renter(adult(36, earned_income=2_500_000), adult(35, relation="spouse"), *kids)
    per = 1_000_000 - (30_000_000 - 21_000_000) * 500_000 / (70_000_000 - 21_000_000)
    assert res(hh, "ctc").annual == int(per * 2)


# --- Cross-programme ----------------------------------------------------------------------

def test_energy_voucher_unknown_without_nbls():
    hh = renter(adult(70))
    r = energy_voucher(hh, load(2026).fork(), ON, {})
    assert r.eligible is None


def test_energy_voucher_for_elderly_recipient():
    assert res(renter(adult(70)), "energy_voucher").annual == 295200
