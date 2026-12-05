# claude_cloud

Free, bilingual (Korean/English), single-file public-interest tools for people in South Korea. Each one works offline and sends no data anywhere.

| Tool | Folder | Live page |
|---|---|---|
| 전세 안전 진단 · Jeonse Safety Check | [`jeonse-check/`](jeonse-check/index.html) | [open](https://claude.ai/artifact/5ivowv9Q33z2Uvrfu3d3LE) |
| 보이스피싱 판별기 · Phone Scam Check | [`phishing-check/`](phishing-check/index.html) | [open](https://claude.ai/artifact/JUcoMByze1bgTXdjNBd9eg) |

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
