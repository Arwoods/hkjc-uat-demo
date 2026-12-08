# HKJC Betting Systems UAT Automation Demo

Focused Python + XML + pytest UAT automation project built for **HKJC UAT Tester (Betting Systems Implementation)** interview preparation.

## Project Structure

```text
hkjc-uat-demo/
├── src/
│   ├── betslip_validator.py      # Module 1: 2-layer XML bet-slip validator (HR, FB, MK6)
│   ├── odds_feed_validator.py    # Module 1: XML race-card & live odds feed validator
│   └── settlement_engine.py      # Module 2: Deterministic HKJC business rules (Decimal math)
├── sample_data/
│   ├── betslips/                 # Valid & invalid sample XML bet-slips
│   └── odds_feeds/               # Valid & invalid sample XML race-card feeds
├── test_data/
│   └── bva_rules.json            # Module 2: Externalized Boundary Value Analysis (BVA) test data
├── tests/
│   ├── conftest.py               # Module 3: pytest-html RTM columns, severity & UAT summary
│   ├── test_xml_validators.py    # Module 1 wrapped in pytest (REQ-XML-01, REQ-XML-02)
│   └── test_settlement_rules.py  # Module 2 parameterized BVA suite (REQ-HR/FB/FIN)
├── reports/
│   └── uat_report.html           # Module 3: Generated stakeholder-ready HTML UAT report
├── run_module1_demo.py           # Standalone CLI demo for Module 1
├── pytest.ini
└── requirements.txt
```

## Quick Start

Install dependencies:
```powershell
python -m pip install -r requirements.txt
```

Run Module 1 standalone XML demo:
```powershell
python run_module1_demo.py
```

Run Modules 1–3 (all 33 automated UAT tests + generate HTML report):
```powershell
python -m pytest -v
```
Then open `reports/uat_report.html` in your browser to view the stakeholder-ready UAT Execution Report.
