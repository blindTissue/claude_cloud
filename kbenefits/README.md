# kbenefits — Korean welfare and tax-credit rules as code

`kbenefits` is an open-source Python library that encodes the rules of major South Korean
benefits and tax credits. Give it a household and it tells you which programmes the
household qualifies for, how much each pays, and why — check by check, with the source of
every number it used.

It is in the spirit of [PolicyEngine](https://policyengine.org) and
[OpenFisca](https://openfisca.org), which do this for other countries. Korea has the
information (복지로 lists hundreds of services) but no open, testable model of the
eligibility rules themselves. Eligibility depends on interacting calculations — 소득인정액,
기준 중위소득 percentages, regional asset deductions — and people miss benefits they are owed
because the rules are hard to apply by hand.

> **Not an official determination.** Results are estimates for screening. Final decisions
> are made by the community centre (주민센터), the National Pension Service or the National
> Tax Service. Several 2026 parameters are not yet confirmed against official notices; the
> library flags every result that uses one.

## What it covers (2026 rules)

| Programme | Module | Amount computed | Notes |
|---|---|---|---|
| 생계급여 Livelihood benefit | `nbls` | monthly | 32% of median minus 소득인정액 |
| 의료급여 Medical benefit | `nbls` | eligibility | 40% of median |
| 주거급여 Housing benefit | `nbls` | monthly | standard rent by 급지 and size, 30% self-burden |
| 교육급여 Education benefit | `nbls` | yearly | per-child activity support |
| 차상위계층 Near-poor status | `nbls` | eligibility | unlocks many discounts |
| 기초연금 Basic Pension | `basic_pension` | monthly | couple reduction, income-reversal cut |
| 장애인연금 Disability Pension | `disability_pension` | monthly | basic benefit; income test approximated |
| 한부모 아동양육비 Single-parent allowance | `single_parent` | monthly | incl. teen-parent rates |
| 부모급여 Parent benefit | `child` | monthly | |
| 아동수당 Child allowance | `child` | monthly | incl. regional top-ups |
| 첫만남이용권 First-meeting voucher | `child` | once | by birth order |
| 근로장려금 EITC | `eitc` | yearly | three household types, asset halving |
| 자녀장려금 Child tax credit | `eitc` | yearly | |
| 에너지바우처 Energy voucher | `energy` | yearly | depends on NBLS status |
| 청년월세 Youth rent support | `youth` | monthly | |
| 청년 버팀목 전세대출 Youth jeonse loan | `youth` | loan limit | |

Programmes interact the way the real rules do. Basic Pension and Disability Pension count as
income for the livelihood benefit (so a pensioner's livelihood benefit falls by the pension
amount). The energy voucher needs NBLS status. The single-parent allowance uses NBLS-style
recognised income.

## Quick start

```bash
pip install -e .
kbenefits examples/elderly_renter.json --lang en
```

```text
● Housing benefit              366,665원/mo
● Basic Pension                349,700원/mo
● Livelihood benefit           170,856원/mo
    - Basic Pension and Disability Pension count as income, so the livelihood benefit is reduced by the same amount.
● Energy voucher               295,200원/yr
● Medical benefit
...
Cash and vouchers, yearly value: 10,941,852원
```

From Python:

```python
from datetime import date
from kbenefits import Household, Person, Region, Tenure, evaluate, summary

hh = Household(
    members=[Person(birth=date(1950, 3, 1), public_pension=300_000)],
    region=Region.SEOUL, tenure=Tenure.MONTHLY_RENT, monthly_rent=350_000,
)
for r in evaluate(hh):
    print(r.name_en, r.eligible, r.monthly, [c.label_en for c in r.checks])
print(summary(evaluate(hh)))
```

`kbenefits.web.evaluate_json` takes and returns JSON; the browser calculator uses it under
Pyodide, so the web page runs exactly this code.

## How it is built

```
src/kbenefits/
  household.py      Household, Person, Assets and enums (money in won per month)
  params.py         Parameter store: every number with source and verification status
  data/2026.json    The 2026 parameters
  programs/         One module per programme family, registered with @program
  engine.py         Runs every programme in order, sharing results through ctx
  result.py         Result: eligibility, amounts, each check, notes, parameters used
  cli.py, web.py    Command line and JSON front ends
```

**Parameters are data, not code.** Each leaf in `data/<year>.json` looks like:

```json
{"value": 0.32, "source": "https://...", "verified": true, "note": "..."}
```

Programme code never contains a rate or threshold. Results record every parameter they read,
and `Result.unverified_params` lists the ones not yet confirmed, so a front end can warn.

**Three-valued eligibility.** `eligible` is `True`, `False` or `None` (unknown: a needed
input or parameter is missing). A missing parameter for a year makes that programme return
`None` with a note, rather than crashing the whole evaluation.

### Adding a year

Copy `data/2026.json` to `data/2027.json`, update values and sources, and run the tests with
the new year. Programme logic changes only when a rule changes shape.

### Adding a programme

Write a function `(household, params, on, ctx) -> Result | list[Result]`, decorate it with
`@program("id")`, add its parameters to the year file and its module to `load_all()`, and add
hand-checked tests in `tests/`.

## Verification status

The build environment could not reach `.go.kr` sites, so 2026 values were collected from
local-government pages, news reports and secondary sources that quote the official notices
(MOHW 2025-135 for median income, MOLIT 2025-506 for housing rents, and others). Values that
two or more independent sources agree on are marked verified. Values marked unverified include
the NBLS basic asset deduction for housing/education, the residential-property cap, the
deposit-to-rent conversion rate, some EITC/CTC breakpoints and the teen single-parent rates.
Checking these against the official 사업안내 documents is the most useful contribution.

## Known limitations

- 부양의무자 (family-support obligor) rules are a single flag.
- Disability and livelihood-use car exemptions are not modelled; low-value cars are a flag.
- EITC uses last year's income estimated as monthly × 12 and a smooth formula instead of the
  official bracket table (differences of a few thousand won).
- The Basic Pension's National Pension linkage reduction is not modelled.
- Disability Pension income is approximated with the Basic Pension method; its additional
  benefit is only noted.
- Housing-benefit rents for 7+ person households use the 6-person figure.
- Regional (시·군·구) programmes beyond the child-allowance top-ups are not covered.

## Tests

```bash
pytest
```

39 hand-checked cases, each computed from the published rule rather than from the code.

## Licence

MIT.
