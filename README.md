# claude_cloud

## kbenefits — Korean welfare rules as code

**[`kbenefits/`](kbenefits/)** is an open-source Python library that encodes the 2026 rules of
16 Korean benefits and tax credits: basic livelihood security (livelihood, medical, housing,
education, near-poor), Basic Pension, Disability Pension, single-parent allowance, parent
benefit, child allowance, first-meeting voucher, EITC, child tax credit, energy voucher, youth
rent support and the youth jeonse loan. It computes 소득인정액 and the interactions between
programmes, shows every check and the source of every parameter, and has 39 hand-checked tests.
See [`kbenefits/README.md`](kbenefits/README.md).

**[`benefits-calculator/`](benefits-calculator/)** — 놓친 복지 계산기 · Missed benefits
calculator ([open](https://claude.ai/artifact/9JwyAKP8KCzWVMciVcQgcV)) runs that library
unchanged in the browser with Pyodide. Enter a household; it shows what you may be missing per
year, line by line with the working. Rebuild its `py.json` after changing the library:
`python3 benefits-calculator/build.py`.

## Single-page tools

Free, bilingual (Korean/English), single-file public-interest tools for people in South Korea. Each one works offline and sends no data anywhere.

| Tool | Folder | Live page |
|---|---|---|
| 전세 안전 진단 · Jeonse Safety Check | [`jeonse-check/`](jeonse-check/index.html) | [open](https://claude.ai/artifact/5ivowv9Q33z2Uvrfu3d3LE) |
| 보이스피싱 판별기 · Phone Scam Check | [`phishing-check/`](phishing-check/index.html) | [open](https://claude.ai/artifact/JUcoMByze1bgTXdjNBd9eg) |
| 내 월급 체불 계산기 · Unpaid Wage Check | [`wage-check/`](wage-check/index.html) | [open](https://claude.ai/artifact/TWCcVUYLWHL27SA75sMZno) |
| 겨울 난방비 지원 찾기 · Winter Heating Help | [`energy-voucher/`](energy-voucher/index.html) | [open](https://claude.ai/artifact/TCcKAH21qVx22Dw5CyR9Ff) |
| 출산 지원금 계산기 · Baby Benefits Calculator | [`baby-benefits/`](baby-benefits/index.html) | [open](https://claude.ai/artifact/ERn34XZVG45pU13QsMkMG6) |
| 힘든 친구 곁에 있는 법 · Helping a Friend in Crisis | [`crisis-help/`](crisis-help/index.html) | [open](https://claude.ai/artifact/KabZzra7uaGiQWEme8QHti) |
| 청년 주거지원 찾기 · Youth Housing Support | [`youth-housing/`](youth-housing/index.html) | [open](https://claude.ai/artifact/1Jr8QmPwtLGUbufHVzA6Ew) |

## 전세 안전 진단 · Jeonse Safety Check — [`jeonse-check/`](jeonse-check/index.html)

A free, bilingual (Korean/English), single-file web tool that helps renters in South Korea check a jeonse lease **before** they sign. It sends no data anywhere and works offline: open `jeonse-check/index.html` in any browser.

**Why:** Since 2022, jeonse fraud (전세사기) has wiped out the deposits of tens of thousands of mostly young tenants. A jeonse deposit is often a household's entire savings. Many victims missed warning signs a simple check would have caught: a deposit near or above the home's real value, trust registrations, senior tenants in multi-unit houses, or ineligibility for deposit insurance.

**What it does**
- Deposit-to-price and total-debt ratios, with the 60/70/80% risk bands used in Korean practice
- Auction-recovery model: senior mortgages, earlier tenants, small-tenant priority repayment (최우선변제) by region, and an adjustable auction price
- Estimated HUG deposit-return guarantee eligibility (₩700M/₩500M caps, 90% rule, official price × 140% for non-apartments)
- A checklist of 14 red flags from real fraud patterns (trust registration, seizure, straw-owner transfer, rebates, refused tax certificate, and more) that changes the verdict
- A step-by-step guide from viewing to move-in, with official sites
- What to do if you're already a victim: lease registration order, insurance claim, victim status under the special act, Legal Aid 132

**Caveats:** These are simplified estimates based on public rules as of December 2026. They are not legal advice. Tax arrears, auction costs and mortgage dates can change real outcomes.

## 보이스피싱 판별기 · Phone Scam Check — [`phishing-check/`](phishing-check/index.html)

Voice-phishing losses in Korea hit a record of about ₩1.26 trillion in 2025 (National Police Agency figures). This tool lets someone tick what a caller said or asked, **while still on the call**, and see a live verdict on a phone mock-up. The rule is simple: real agencies never ask for a "safe account" transfer, an app install, a cash handover or verification codes.

- 13 red flags in three groups (what they asked, what they claimed, the situation) covering agency impersonation, loan bait, "new number" family scams, smishing, investment chat rooms and deepfakes
- "Already sent money?" emergency steps in order: 112 or bank payment freeze, airplane mode if an app was installed, police incident confirmation, written refund claim within 3 business days, and blocking follow-up damage (payinfo.or.kr, pd.fss.or.kr, msafer.or.kr)
- Key numbers: 112 (police and payment freeze), 1332 (FSS), 118 (KISA)
- Prevention: family code word, blocking phones opened in your name, bank safety settings
- A copy-ready warning message to send to parents in a family chat

## 내 월급 체불 계산기 · Unpaid Wage Check — [`wage-check/`](wage-check/index.html)

A pay-slip calculator for part-timers, migrant workers and anyone at a small workplace. It shows what the law says you should be paid each month and how much you're missing.

- Minimum wage for 2026 (₩10,320/h) and 2027 (₩10,700/h), weekly holiday pay (15+ contracted hours a week with full attendance), and overtime and night premiums (5+ employees only)
- Months converted on the ministry's 209-hour basis; unpaid total over up to 36 months (the 3-year claim limit)
- Busts common myths: "under 5 staff means no holiday pay", "foreigners don't get the minimum wage", "part-timers get no severance", "probation means below minimum"
- How to recover wages: evidence, a written demand, a labour-ministry complaint (labor.moel.go.kr), substitute payment, free legal aid
- Numbers: 1350 (labour ministry), 1644-0644 (migrant workers, own language), 132 (Legal Aid)
- One-tap copy of a polite demand message to send the employer

## 겨울 난방비 지원 찾기 · Winter Heating Help — [`energy-voucher/`](energy-voucher/index.html)

Five tap-to-answer questions show whether a household, often an older parent or neighbour, qualifies for the 2026 energy voucher (에너지바우처), how much it would get and which bill discounts apply. A countdown shows the days left before the **31 December 2026** application deadline.

- Annual voucher by household size: ₩295,200 to ₩701,300, plus ₩147,000 extra for kerosene/LPG homes (loaded from 9 Dec)
- Handles the rule that briquette coupons or emergency winter fuel aid leave only the summer part of the voucher
- City-gas, district-heating and electricity discounts for benefit recipients and the near-poverty (차상위) group
- How to apply (community centre or bokjiro.go.kr, proxy applications allowed), how the voucher is used, and where to check the balance
- Cold-snap check-in advice for older people, hypothermia signs (119), emergency welfare (129), voucher helpline 1600-3190

## 출산 지원금 계산기 · Baby Benefits Calculator — [`baby-benefits/`](baby-benefits/index.html)

A month-by-month chart, styled like a baby handbook's growth chart, of the cash support a child gets regardless of income.

- Parent benefit (₩1M a month at age 0, ₩500k at age 1), child allowance (₩100k a month under age 9 in 2026) and first-meeting voucher (₩2M first child, ₩3M each later child), counted per child for twins and triplets
- Totals for the first 2 years and for the child allowance over 9 years; notes on the daycare offset and regional top-ups
- A "day N since birth" reminder to apply within 60 days, and the One-Stop Service checklist
- A clearly labelled section on the **2027 overhaul** passed in the 2 Dec 2026 budget: ₩200k/month basic child allowance and a lump-sum baby welcome payment of ₩10M/12M/15M. It still needs a law amendment, so amounts are shown as planned, not calculated

## 힘든 친구 곁에 있는 법 · Helping a Friend in Crisis — [`crisis-help/`](crisis-help/index.html)

A calm, step-by-step guide for someone worried about a friend or family member. It's built on the four steps of Korea's "See, Listen, Speak" (보고 듣고 말하기) gatekeeper training (notice, ask, listen, connect), plus a fifth: stay close.

- For each step: words to say, which you can copy straight into KakaoTalk, and phrases to avoid, with the reason
- Changes worth noticing, framed so people reach out early; reassures that asking directly does not put the idea in someone's head
- Where to connect them: 109 (24 h), 마들랜 text/KakaoTalk counselling (24 h), 1577-0199, 1388; what to do if 109 doesn't connect; 119/112 for immediate danger
- Guidance on secrecy requests and on looking after yourself
- Written to safe-messaging guidelines: no methods, no sensational statistics, no risk "scores", and help shown from the very first line

## 청년 주거지원 찾기 · Youth Housing Support — [`youth-housing/`](youth-housing/index.html)

An application-form-style checker for people aged 19–34 renting their first place. Each programme's criteria are ticked or crossed live.

- Youth rent support (청년월세지원): up to ₩200k a month for 24 months, checked against the youth household (≤60% of median income), the parents' household (≤100%), deposit ≤₩50M and rent ≤₩700k
- Youth Beotimmok jeonse loan: income ≤₩50M/yr (₩75M newly-wed), net assets ≤₩345M, deposit ≤₩300M; loan up to ₩150M or 80% of the deposit
- 2026 standard median income table (₩2,564,238 for 1 person to ₩6,494,738 for 4)
- Points to public rental (myhome.go.kr), city and provincial rent programmes, and the Jeonse Safety Check before borrowing
- Criteria the sources disagree on (asset limit, application window, rent cap) are marked "?" with a prompt to check the official notice
