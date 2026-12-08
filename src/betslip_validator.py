"""
Module 1: 2-Layer XML Bet-Slip Validator for HKJC UAT Demo
- Layer 1 (Common Envelope): Validates XML syntax and fields shared by all products.
- Layer 2 (Product-Specific): Routes to Horse Racing (HR), Football (FB), or Mark Six (MK6) rules.
"""

import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

VALID_CHANNELS = {"eWin", "OCBB", "Telebet", "Classic3in1", "RacingTouch"}
VALID_VENUES = {"ST", "HV"}

# Data-driven pool rules for Horse Racing (easy to extend without rewriting logic)
HORSE_RACING_POOL_RULES = {
    "WIN": {"min_runners": 1, "min_unit_stake": 10},
    "PLA": {"min_runners": 1, "min_unit_stake": 10},
    "QIN": {"min_runners": 2, "min_unit_stake": 10},
    "QPL": {"min_runners": 2, "min_unit_stake": 10},
    "FCT": {"min_runners": 2, "min_unit_stake": 10},
    "TRI": {"min_runners": 3, "min_unit_stake": 10},
    "TCE": {"min_runners": 3, "min_unit_stake": 10},
    "F-F": {"min_runners": 4, "min_unit_stake": 10},
    "QTT": {"min_runners": 4, "min_unit_stake": 10},
}

# Data-driven market rules for Football
FOOTBALL_MARKET_RULES = {
    "HAD": {"min_unit_stake": 10},
    "HDC": {"min_unit_stake": 200},  # HKJC Handicap minimum stake is HK$200
    "HHAD": {"min_unit_stake": 10},
    "HILO": {"min_unit_stake": 10},
    "SGAU": {"min_unit_stake": 10},  # Same Game All Up
}


def _get_text(parent: ET.Element, tag: str) -> str | None:
    """Safely extracts trimmed text from a child tag, or returns None if missing/empty."""
    elem = parent.find(tag)
    if elem is None or elem.text is None or not elem.text.strip():
        return None
    return elem.text.strip()


def _validate_horse_racing(root: ET.Element, unit_stake: float) -> list[str]:
    """Layer 2 validator for Horse Racing (HR) bet-slips."""
    errors = []

    required = ["MeetingDate", "Venue", "RaceNo", "PoolCode"]
    for field in required:
        if _get_text(root, field) is None:
            errors.append(f"[HR] Missing or empty required field: <{field}>")

    if errors:
        return errors

    # Validate MeetingDate format (YYYY-MM-DD)
    meeting_date = _get_text(root, "MeetingDate")
    try:
        datetime.strptime(meeting_date, "%Y-%m-%d")
    except ValueError:
        errors.append(f"[HR] Invalid MeetingDate format (expected YYYY-MM-DD): {meeting_date}")

    # Validate Venue
    venue = _get_text(root, "Venue")
    if venue not in VALID_VENUES:
        errors.append(f"[HR] Invalid Venue '{venue}' (expected one of {sorted(VALID_VENUES)})")

    # Validate RaceNo
    race_no_raw = _get_text(root, "RaceNo")
    try:
        race_no = int(race_no_raw)
        if not (1 <= race_no <= 11):
            errors.append(f"[HR] RaceNo out of valid range (1-11): {race_no}")
    except ValueError:
        errors.append(f"[HR] RaceNo must be an integer, got: {race_no_raw}")

    # Validate PoolCode against data-driven rule table
    pool_code = _get_text(root, "PoolCode")
    if pool_code not in HORSE_RACING_POOL_RULES:
        errors.append(f"[HR] Unsupported PoolCode: {pool_code}")
        return errors

    rule = HORSE_RACING_POOL_RULES[pool_code]

    # Validate Runners & catch duplicates
    runner_elems = root.findall("./Runners/HorseNo")
    runners = [r.text.strip() for r in runner_elems if r.text and r.text.strip()]

    if not runners:
        errors.append("[HR] At least one <HorseNo> is required under <Runners>")
    else:
        # Check each horse number is a valid positive integer (1-14 in HK racing)
        for horse in runners:
            if not horse.isdigit() or not (1 <= int(horse) <= 14):
                errors.append(f"[HR] Invalid HorseNo (expected 1-14): {horse}")

        # Catch duplicate runner IDs using a set
        if len(runners) != len(set(runners)):
            errors.append(f"[HR] Duplicate runner IDs detected: {runners}")

        # Check pool minimum runner count
        if len(set(runners)) < rule["min_runners"]:
            errors.append(
                f"[HR] Pool '{pool_code}' requires at least {rule['min_runners']} unique runner(s), "
                f"got {len(set(runners))}"
            )

    # Check Flexi Bet flag vs standard minimum unit stake
    is_flexi = (_get_text(root, "FlexiBet") or "false").lower() == "true"
    if not is_flexi and unit_stake < rule["min_unit_stake"]:
        errors.append(
            f"[HR] Standard {pool_code} requires UnitStake >= ${rule['min_unit_stake']}, got ${unit_stake}"
        )

    return errors


def _validate_football(root: ET.Element, unit_stake: float) -> list[str]:
    """Layer 2 validator for Football (FB) bet-slips."""
    errors = []

    required = ["MatchID", "MarketCode", "Selection", "LockedOdds"]
    for field in required:
        if _get_text(root, field) is None:
            errors.append(f"[FB] Missing or empty required field: <{field}>")

    if errors:
        return errors

    market_code = _get_text(root, "MarketCode")
    if market_code not in FOOTBALL_MARKET_RULES:
        errors.append(f"[FB] Unsupported MarketCode: {market_code}")
    else:
        min_stake = FOOTBALL_MARKET_RULES[market_code]["min_unit_stake"]
        if unit_stake < min_stake:
            errors.append(
                f"[FB] Market '{market_code}' requires UnitStake >= ${min_stake}, got ${unit_stake}"
            )

    # Fixed odds must be > 1.00
    odds_raw = _get_text(root, "LockedOdds")
    try:
        odds = float(odds_raw)
        if odds <= 1.0:
            errors.append(f"[FB] LockedOdds must be > 1.00, got: {odds}")
    except ValueError:
        errors.append(f"[FB] LockedOdds must be numeric, got: {odds_raw}")

    return errors


def _validate_marksix(root: ET.Element, unit_stake: float) -> list[str]:
    """Layer 2 validator for Mark Six (MK6) bet-slips."""
    errors = []

    required = ["DrawNo", "EntryType"]
    for field in required:
        if _get_text(root, field) is None:
            errors.append(f"[MK6] Missing or empty required field: <{field}>")

    if errors:
        return errors

    entry_type = _get_text(root, "EntryType")
    if entry_type not in {"Single", "Multiple", "Banker"}:
        errors.append(f"[MK6] Invalid EntryType: {entry_type}")

    # Single entry requires $10 unit; Multiple/Banker allows $5 partial unit or $10 full unit
    if entry_type == "Single" and unit_stake != 10:
        errors.append(f"[MK6] Single entry must have UnitStake of $10, got ${unit_stake}")
    elif entry_type in {"Multiple", "Banker"} and unit_stake not in {5, 10}:
        errors.append(f"[MK6] {entry_type} entry UnitStake must be $5 or $10, got ${unit_stake}")

    num_elems = root.findall("./Numbers/Num")
    nums = [n.text.strip() for n in num_elems if n.text and n.text.strip()]

    if len(nums) != len(set(nums)):
        errors.append(f"[MK6] Duplicate numbers detected: {nums}")

    for n in nums:
        if not n.isdigit() or not (1 <= int(n) <= 49):
            errors.append(f"[MK6] Number out of range (1-49): {n}")

    if entry_type == "Single" and len(nums) != 6:
        errors.append(f"[MK6] Single entry must contain exactly 6 numbers, got {len(nums)}")
    elif entry_type == "Multiple" and len(nums) < 7:
        errors.append(f"[MK6] Multiple entry must contain at least 7 numbers, got {len(nums)}")

    return errors


def validate_betslip_xml(xml_string: str) -> list[str]:
    """
    Main entry point (2-Layer Validator).
    Returns a list of error strings. Empty list means PASS.
    """
    errors = []

    # Layer 0: Well-formed XML syntax check
    try:
        root = ET.fromstring(xml_string)
    except ET.ParseError as exc:
        return [f"[XML] Malformed XML payload: {exc}"]

    if root.tag != "BetSlip":
        return [f"[XML] Unexpected root tag <{root.tag}> (expected <BetSlip>)"]

    # Layer 1: Common envelope checks (shared across all products)
    common_fields = ["BetID", "Channel", "ProductType", "UnitStake"]
    for field in common_fields:
        if _get_text(root, field) is None:
            errors.append(f"[COMMON] Missing or empty required field: <{field}>")

    if errors:
        return errors

    channel = _get_text(root, "Channel")
    if channel not in VALID_CHANNELS:
        errors.append(f"[COMMON] Invalid Channel '{channel}' (expected one of {sorted(VALID_CHANNELS)})")

    unit_stake_raw = _get_text(root, "UnitStake")
    try:
        unit_stake = float(unit_stake_raw)
        if unit_stake <= 0:
            errors.append(f"[COMMON] UnitStake must be positive, got: {unit_stake}")
    except ValueError:
        errors.append(f"[COMMON] UnitStake must be a number, got: {unit_stake_raw}")
        return errors

    # Layer 2: Product-specific dispatch
    product_type = _get_text(root, "ProductType")
    if product_type == "HR":
        errors.extend(_validate_horse_racing(root, unit_stake))
    elif product_type == "FB":
        errors.extend(_validate_football(root, unit_stake))
    elif product_type == "MK6":
        errors.extend(_validate_marksix(root, unit_stake))
    else:
        errors.append(f"[COMMON] Unsupported ProductType: {product_type}")

    return errors


def validate_betslip_file(file_path: str | Path) -> list[str]:
    """Convenience helper to validate an XML file from disk."""
    content = Path(file_path).read_text(encoding="utf-8")
    return validate_betslip_xml(content)
