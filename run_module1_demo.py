"""
Module 1 Demo Runner
Runs the XML Bet-Slip Validator and Odds Feed Validator against all sample XML payloads.
"""

from pathlib import Path
from src.betslip_validator import validate_betslip_file
from src.odds_feed_validator import validate_odds_feed_file

BASE_DIR = Path(__file__).parent


def run_folder(title: str, folder: Path, validator_fn) -> None:
    print("=" * 68)
    print(f" {title}")
    print("=" * 68)
    for xml_file in sorted(folder.glob("*.xml")):
        errors = validator_fn(xml_file)
        status = "PASS" if not errors else "FAIL"
        print(f"[{status}] {xml_file.name}")
        for err in errors:
            print(f"       -> {err}")
    print()


if __name__ == "__main__":
    run_folder(
        "PART A: XML BET-SLIP VALIDATION (2-Layer: Common + Product Rules)",
        BASE_DIR / "sample_data" / "betslips",
        validate_betslip_file,
    )
    run_folder(
        "PART B: XML RACE-CARD & ODDS FEED VALIDATION",
        BASE_DIR / "sample_data" / "odds_feeds",
        validate_odds_feed_file,
    )
