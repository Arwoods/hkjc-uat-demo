"""
Module 1 XML Validators wrapped as automated pytest cases (REQ-XML-01 & REQ-XML-02).
"""

from pathlib import Path
import pytest

from src.betslip_validator import validate_betslip_file
from src.odds_feed_validator import validate_odds_feed_file

SAMPLE_DIR = Path(__file__).parent.parent / "sample_data"


@pytest.mark.parametrize(
    "filename, expect_valid",
    [
        ("01_hr_valid_qin.xml", True),
        ("02_hr_invalid_duplicate_runner.xml", False),
        ("03_hr_invalid_missing_fields.xml", False),
        ("04_hr_malformed.xml", False),
        ("05_fb_valid_had.xml", True),
        ("06_fb_invalid_handicap_stake.xml", False),
        ("07_mk6_valid_single.xml", True),
    ],
)
def test_req_xml_01_betslip_validation(filename, expect_valid):
    errors = validate_betslip_file(SAMPLE_DIR / "betslips" / filename)
    assert (len(errors) == 0) is expect_valid, f"Unexpected errors for {filename}: {errors}"


@pytest.mark.parametrize(
    "filename, expect_valid",
    [
        ("01_race_card_valid.xml", True),
        ("02_race_card_invalid.xml", False),
    ],
)
def test_req_xml_02_odds_feed_validation(filename, expect_valid):
    errors = validate_odds_feed_file(SAMPLE_DIR / "odds_feeds" / filename)
    assert (len(errors) == 0) is expect_valid, f"Unexpected errors for {filename}: {errors}"
