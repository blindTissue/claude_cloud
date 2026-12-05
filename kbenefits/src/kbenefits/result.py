"""Result types returned by every programme."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .params import Param


@dataclass
class Check:
    """One eligibility condition and whether the household meets it.

    ``passed`` is None when the engine cannot tell (missing input or a rule that
    needs an official judgement), so the caller can show it as "check this".
    """

    label_ko: str
    label_en: str
    passed: Optional[bool]


@dataclass
class Result:
    program: str
    name_ko: str
    name_en: str
    eligible: Optional[bool]
    monthly: int = 0            # recurring cash or voucher per month (won)
    annual: int = 0             # amount per year where the programme is annual
    once: int = 0               # one-off payment (won)
    loan_limit: int = 0         # for loan programmes (won)
    checks: list[Check] = field(default_factory=list)
    notes_ko: list[str] = field(default_factory=list)
    notes_en: list[str] = field(default_factory=list)
    apply_ko: str = ""
    apply_en: str = ""
    params_used: list[Param] = field(default_factory=list)

    @property
    def unverified_params(self) -> list[Param]:
        return [p for p in self.params_used if not p.verified]

    @property
    def yearly_value(self) -> int:
        """Rough value over a year, for ranking: monthly*12 + annual + once (loans excluded)."""
        return self.monthly * 12 + self.annual + self.once

    def note(self, ko: str, en: str) -> None:
        self.notes_ko.append(ko)
        self.notes_en.append(en)

    def check(self, ko: str, en: str, passed: Optional[bool]) -> Optional[bool]:
        self.checks.append(Check(ko, en, passed))
        return passed

    def to_dict(self) -> dict:
        return {
            "program": self.program,
            "name": {"ko": self.name_ko, "en": self.name_en},
            "eligible": self.eligible,
            "monthly": self.monthly,
            "annual": self.annual,
            "once": self.once,
            "loan_limit": self.loan_limit,
            "yearly": self.yearly_value,
            "checks": [{"ko": c.label_ko, "en": c.label_en, "passed": c.passed} for c in self.checks],
            "notes": {"ko": self.notes_ko, "en": self.notes_en},
            "apply": {"ko": self.apply_ko, "en": self.apply_en},
            "unverified_params": [p.path for p in self.unverified_params],
            "sources": sorted({p.source for p in self.params_used if p.source}),
        }


def all_passed(checks: list[Check]) -> Optional[bool]:
    """False if any check failed, None if none failed but some are unknown, else True."""
    if any(c.passed is False for c in checks):
        return False
    if any(c.passed is None for c in checks):
        return None
    return True
