"""Household model.

Money is in won (KRW) per month unless the field name says otherwise.
Dates are ``datetime.date``. A household is evaluated as of a reference date.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class Region(str, Enum):
    """Regions used by Korean benefit rules. Programs map these to their own tiers."""

    SEOUL = "seoul"
    GYEONGGI = "gyeonggi"          # incl. Incheon for most housing/asset rules
    INCHEON = "incheon"
    METRO_CITY = "metro_city"      # 광역시 (Busan, Daegu, Gwangju, Daejeon, Ulsan), Sejong
    OTHER = "other"                # other cities and rural areas

    @property
    def capital_area(self) -> bool:
        return self in (Region.SEOUL, Region.GYEONGGI, Region.INCHEON)


class Disability(str, Enum):
    NONE = "none"
    MILD = "mild"        # 장애의 정도가 심하지 않은 장애인
    SEVERE = "severe"    # 장애의 정도가 심한 장애인 (중증)


class Tenure(str, Enum):
    OWN = "own"
    JEONSE = "jeonse"
    MONTHLY_RENT = "monthly_rent"   # 월세 / 보증부월세
    FREE = "free"                   # living rent-free (e.g. with family)


class Fuel(str, Enum):
    CITY_GAS = "city_gas"
    DISTRICT_HEATING = "district_heating"
    KEROSENE_LPG = "kerosene_lpg"
    BRIQUETTE = "briquette"
    ELECTRIC = "electric"


@dataclass
class Person:
    birth: date
    relation: str = "self"              # self | spouse | child | parent | other
    disability: Disability = Disability.NONE
    pregnant: bool = False
    rare_or_intractable_illness: bool = False
    # Monthly incomes (won, before tax)
    earned_income: int = 0              # 근로소득
    business_income: int = 0            # 사업소득
    property_income: int = 0            # 재산소득 (interest, rent received)
    public_pension: int = 0             # 국민연금 등 공적연금
    other_income: int = 0               # 사적이전·기타
    receives_occupational_pension: bool = False   # 공무원·군인·사학연금 등 (excludes Basic Pension)
    birth_order: Optional[int] = None   # for children: 1 = first child, 2 = second, ...

    def age(self, on: date) -> int:
        """International (만) age on a date."""
        years = on.year - self.birth.year
        if (on.month, on.day) < (self.birth.month, self.birth.day):
            years -= 1
        return years

    def age_months(self, on: date) -> int:
        months = (on.year - self.birth.year) * 12 + (on.month - self.birth.month)
        if on.day < self.birth.day:
            months -= 1
        return months

    @property
    def monthly_income(self) -> int:
        return (self.earned_income + self.business_income + self.property_income
                + self.public_pension + self.other_income)


@dataclass
class Assets:
    """Household assets in won (stock values, not monthly)."""

    housing: int = 0          # 주거용 재산 (own home, or deposit on the home you live in)
    general: int = 0          # 일반재산 (other land and buildings, other deposits)
    financial: int = 0        # 금융재산 (savings, stocks, insurance cash value)
    car: int = 0              # 자동차 value
    debt: int = 0             # 부채 recognised for welfare (mortgage, deposit loans)
    car_low_value: bool = False   # under 2,000cc and (10+ years old or worth under ₩5M)

    @property
    def net(self) -> int:
        return self.housing + self.general + self.financial + self.car - self.debt


@dataclass
class Household:
    members: list[Person]
    region: Region = Region.SEOUL
    population_decline_area: bool = False
    rural: bool = False                 # 농어촌 (읍·면), for Basic Pension property deduction
    special_city: bool = False          # 특례시 (e.g. Suwon, Yongin, Goyang, Changwon): counted as a big city
    tenure: Tenure = Tenure.MONTHLY_RENT
    deposit: int = 0                    # 보증금 (won)
    monthly_rent: int = 0               # 월세 (won)
    home_area_m2: Optional[float] = None
    homeowner: bool = False             # anyone in the household owns a home
    assets: Assets = field(default_factory=Assets)
    heating_fuel: Fuel = Fuel.CITY_GAS
    single_parent: bool = False
    married_years: Optional[float] = None   # years since marriage, if married
    # Youth programmes look at the parents' household (원가구) too
    lives_with_parents: bool = False
    parents_household_size: Optional[int] = None       # incl. the young person
    parents_household_income: Optional[int] = None     # monthly, won
    # Other support already received this year (affects some programmes)
    receives: set[str] = field(default_factory=set)    # e.g. {"briquette_coupon"}
    # Optional override when the household already knows its NBLS status
    nbls_status: Optional[set[str]] = None   # subset of {"livelihood","medical","housing","education","near_poor"}

    @property
    def size(self) -> int:
        return len(self.members)

    @property
    def applicant(self) -> Person:
        for p in self.members:
            if p.relation == "self":
                return p
        return self.members[0]

    def children(self) -> list[Person]:
        return [p for p in self.members if p.relation == "child"]

    @property
    def monthly_income(self) -> int:
        return sum(p.monthly_income for p in self.members)

    @property
    def monthly_earned_income(self) -> int:
        return sum(p.earned_income + p.business_income for p in self.members)
