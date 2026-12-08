# HKJC Betting Systems Implementation — 1-Page UAT Artifact Pack (Sample)

**Release / Project:** Winter Wagering Enhancement — Flexi Bet & Football Same Game All Up (SGAU)  
**UAT Cycle:** Cycle 1 · **Environment:** UAT-Staging (eWin Web, Classic 3-in-1 iOS/Android, OCBB Terminal #04)  
**Prepared By:** UAT Tester · **Date:** 2026-12-07

---

## 1. Requirement Traceability Matrix (RTM)

Maps every signed BRD clause to UAT test cases, channels, execution results, and defects so nothing goes to production untested.

| Req ID | BRD Requirement Summary | Test Case IDs | Channels Tested | Status | Linked Defect |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `REQ-HR-01` | Place pool pays Top 2 for 4–6 starters; Top 3 for 7+ starters; none for 1–3 | `TC-HR-001` – `TC-HR-005` | eWin, OCBB, Telebet | **PASS** | — |
| `REQ-HR-02` | Flexi Bet allows $1 min unit when ticket ≥ $100 (or Quartet $24–<$100) | `TC-HR-010` – `TC-HR-014` | eWin, Classic 3-in-1, OCBB | **PASS** | — |
| `REQ-FB-01` | Football Same Game All Up refunds entire bet if any single leg is voided | `TC-FB-021` – `TC-FB-023` | eWin, Classic 3-in-1 | **FAIL** | `DEF-2026-014` |
| `REQ-FIN-01` | All winning dividends round to nearest HK$0.10 and reconcile in ledger | `TC-FIN-031` – `TC-FIN-034` | Backend Settlement | **PASS** | — |

---

## 2. Sample UAT Test Cases (Test Design & Execution)

| TC ID | Req ID | Test Scenario (Technique) | Precondition & Test Data | Test Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `TC-HR-010` | `REQ-HR-02` | Flexi Bet lower boundary — $99 total for 10 QIN combos *(BVA / Negative)* | UAT Account `UAT_001` (Balance: $5,000); HV Race 4 open | 1. Log in to eWin.<br>2. Select 5 horses in Quinella (10 combos).<br>3. Choose Flexi Bet, enter Total `$99` ($9.90/combo).<br>4. Click **Confirm Bet**. | System rejects bet with message *"Unit bet below $10 minimum for tickets under $100."* Account balance remains `$5,000`. | Error message displayed; no debit recorded in account ledger. | **PASS** |
| `TC-HR-011` | `REQ-HR-02` | Flexi Bet exact boundary — $100 total for 100 QIN combos *(BVA / Positive)* | UAT Account `UAT_001` (Balance: $5,000); HV Race 4 open | 1. Select 100 QIN combinations.<br>2. Choose Flexi Bet, enter Total `$100` ($1/combo).<br>3. Confirm bet & check backend XML/ledger. | Bet accepted; confirmation receipt issued; balance debited `$100` to `$4,900`; XML `<UnitStake>1</UnitStake>` logged. | Bet accepted; ledger shows `$4,900`; XML payload verified. | **PASS** |
| `TC-FB-021` | `REQ-FB-01` | Same Game All Up — 1 leg voided (player did not start) *(Edge Case)* | Account `UAT_002` (Balance: $1,000); Match `ARS vs LIV` | 1. Place $100 SGAU (3 legs: Home Win `2.10`, Player X First Scorer `3.50`, Over 2.5 `1.80`).<br>2. Trigger match settlement with Player X = `VOID`, other 2 legs = `WIN`. | Entire SGAU bet marked **REFUNDED**; exact `$100.00` returned to `UAT_002` ledger. | System settled void leg at `1.00` and paid `$378.00` instead of refunding `$100.00`. | **FAIL** (`DEF-2026-014`) |

---

## 3. Sample Defect Report (Jira / ALM Format)

> **Defect ID:** `DEF-2026-014`  
> **Title:** `[FB][SGAU] Void leg settles at odds 1.00 and pays out remaining legs instead of full refund`  
> **Severity:** `Critical` (Financial / Regulatory non-compliance) · **Priority:** `P1 - Release Blocker`  
> **Status:** Open (Assigned to IT Settlement Team) · **Environment:** UAT-Staging Build `v4.12.3` (eWin & Settlement Engine)  
> **Linked Requirement:** `REQ-FB-01` (Football Betting Rules — Same Game All Up Void Rule)  
>
> **Steps to Reproduce:**
> 1. Log in as `UAT_002` on eWin Staging and place a HK$100 3-leg Same Game All Up on `ARS vs LIV` (`BetID: FB-20261207-8812`).
> 2. In UAT Settlement Simulator, mark Leg 2 (First Goal Scorer) as `VOID` and Legs 1 & 3 as `WIN`.
> 3. Run End-of-Match Settlement Batch and inspect account ledger + XML settlement log.
>
> **Expected Result:** Bet status = `REFUND`; customer receives full stake refund of `HK$100.00`.  
> **Actual Result:** Bet status = `WIN`; system treated SGAU like a Standard All Up (`100 × 2.10 × 1.00 × 1.80 = HK$378.00`), overpaying by `HK$278.00`.  
> **Evidence Attached:** `eWin_betslip_8812.png`, `settlement_batch_log_8812.xml`, `ledger_export.csv`.  
> **Business Impact:** Direct financial overpayment risk and breach of published HKJC Football Betting Rules.

---

## 4. UAT Execution Summary & Go/No-Go Recommendation

| Metric | Count | % |
| :--- | :---: | :---: |
| **Total Test Cases Planned** | 33 | 100% |
| **Passed** | 32 | 97.0% |
| **Failed** | 1 | 3.0% |
| **Blocked / Not Run** | 0 | 0.0% |

* **Open Defects by Severity:** **1 Critical (`DEF-2026-014`)** · 0 High · 0 Medium · 0 Low
* **UAT Recommendation:** **NO-GO** until `DEF-2026-014` is fixed by IT, retested across eWin & Classic 3-in-1, and full Football All Up regression passes with 0 open Critical/High defects.
* **Sign-Off:** UAT Lead `[Pending]` · Sports Business Owner `[Pending]` · IT Delivery Manager `[Pending]`
