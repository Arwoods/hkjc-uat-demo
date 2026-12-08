"""
Module 3: pytest-html Configuration for Stakeholder-Ready HKJC UAT Reports
Adds Requirement Traceability IDs (REQ-*), Product/Channel scope, Severity,
and UAT metadata directly into the generated HTML execution report.
"""

from datetime import datetime
import re
import pytest

REQ_METADATA = {
    "REQ-HR-01": ("Horse Racing · Place Cutoff", "Critical"),
    "REQ-HR-02": ("Horse Racing · Flexi Bet", "High"),
    "REQ-HR-03": ("Horse Racing · Losing Rebate", "High"),
    "REQ-FB-01": ("Football · All Up / SGAU", "Critical"),
    "REQ-FIN-01": ("Settlement · 10c Rounding", "Critical"),
    "REQ-XML-01": ("Multi-Channel · Bet-Slip XML", "High"),
    "REQ-XML-02": ("Upstream Feed · Race-Card XML", "Critical"),
}


def _extract_req_id(nodeid: str) -> str:
    """Extracts REQ-XX-NN from a test function name like test_req_hr_01_..."""
    match = re.search(r"req_([a-z]+)_(\d+)", nodeid, re.IGNORECASE)
    if match:
        return f"REQ-{match.group(1).upper()}-{match.group(2)}"
    return "REQ-GEN-00"


def pytest_html_report_title(report):
    report.title = "HKJC Betting Systems — UAT Execution Report"


def pytest_configure(config):
    """Attach UAT execution metadata to the HTML report header."""
    if hasattr(config, "stash"):
        from pytest_metadata.plugin import metadata_key

        config.stash[metadata_key]["Project"] = "HKJC Betting Systems Implementation (UAT Demo)"
        config.stash[metadata_key]["Channels Covered"] = "eWin, Classic 3-in-1, OCBB, Telebet"
        config.stash[metadata_key]["Products Covered"] = "Horse Racing, Football, Mark Six"
        config.stash[metadata_key]["Executed At"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def pytest_html_results_summary(prefix, summary, postfix):
    prefix.append(
        "<p><strong>UAT Scope:</strong> Deterministic verification of XML Bet-Slip payloads, "
        "Race-Card/Odds feeds, Place cutoffs, Flexi Bet unit thresholds, Losing Rebates, "
        "Football All Up / Same Game All Up void-leg refunds, and 10-cent dividend rounding.</p>"
    )
    prefix.append(
        "<p><strong>Sign-Off Criterion:</strong> 100% pass rate on all Critical &amp; High "
        "severity financial/regulatory requirements (0 open Critical defects).</p>"
    )


def pytest_html_results_table_header(cells):
    cells.insert(1, "<th>Requirement ID</th>")
    cells.insert(2, "<th>Product / Scope</th>")
    cells.insert(3, "<th>Severity</th>")


def pytest_html_results_table_row(report, cells):
    req_id = getattr(report, "req_id", "N/A")
    scope = getattr(report, "scope", "General")
    severity = getattr(report, "severity", "Medium")
    cells.insert(1, f"<td><code>{req_id}</code></td>")
    cells.insert(2, f"<td>{scope}</td>")
    cells.insert(3, f"<td>{severity}</td>")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    req_id = _extract_req_id(item.nodeid)
    scope, severity = REQ_METADATA.get(req_id, ("General UAT", "Medium"))
    report.req_id = req_id
    report.scope = scope
    report.severity = severity
