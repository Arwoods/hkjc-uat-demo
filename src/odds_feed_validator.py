"""
Module 1 (Part B): XML Race-Card & Odds Feed Validator
Validates upstream race-card / live-odds XML feeds before they reach front-end channels.
"""

import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

VALID_VENUES = {"ST", "HV"}
VALID_RUNNER_STATUSES = {"RUN", "SCR"}  # RUN = Active starter, SCR = Scratched


def _get_text(parent: ET.Element, tag: str) -> str | None:
    elem = parent.find(tag)
    if elem is None or elem.text is None or not elem.text.strip():
        return None
    return elem.text.strip()


def validate_odds_feed_xml(xml_string: str) -> list[str]:
    """
    Validates a race-card / odds feed XML string.
    Returns a list of error messages (empty list = PASS).
    """
    errors = []

    try:
        root = ET.fromstring(xml_string)
    except ET.ParseError as exc:
        return [f"[XML] Malformed Odds Feed XML: {exc}"]

    if root.tag != "RaceCard":
        return [f"[XML] Unexpected root tag <{root.tag}> (expected <RaceCard>)"]

    # Header checks
    for field in ["MeetingDate", "Venue", "RaceNo"]:
        if _get_text(root, field) is None:
            errors.append(f"[FEED] Missing or empty header field: <{field}>")

    if errors:
        return errors

    meeting_date = _get_text(root, "MeetingDate")
    try:
        datetime.strptime(meeting_date, "%Y-%m-%d")
    except ValueError:
        errors.append(f"[FEED] Invalid MeetingDate format: {meeting_date}")

    venue = _get_text(root, "Venue")
    if venue not in VALID_VENUES:
        errors.append(f"[FEED] Invalid Venue: {venue}")

    # Runner list checks
    runners = root.findall("./Runners/Runner")
    if not runners:
        errors.append("[FEED] RaceCard contains no <Runner> elements")
        return errors

    seen_horse_nos = set()
    active_starters = 0

    for idx, runner in enumerate(runners, start=1):
        horse_no = _get_text(runner, "HorseNo")
        horse_name = _get_text(runner, "HorseName")
        status = _get_text(runner, "Status")
        win_odds_raw = _get_text(runner, "WinOdds")

        if horse_no is None:
            errors.append(f"[FEED] Runner #{idx} missing <HorseNo>")
            continue

        if horse_no in seen_horse_nos:
            errors.append(f"[FEED] Duplicate HorseNo in RaceCard: {horse_no}")
        seen_horse_nos.add(horse_no)

        if horse_name is None:
            errors.append(f"[FEED] Horse #{horse_no} missing <HorseName>")

        if status not in VALID_RUNNER_STATUSES:
            errors.append(f"[FEED] Horse #{horse_no} has invalid Status '{status}' (expected RUN or SCR)")
            continue

        if status == "RUN":
            active_starters += 1
            if win_odds_raw is None:
                errors.append(f"[FEED] Active Horse #{horse_no} missing <WinOdds>")
            else:
                try:
                    win_odds = float(win_odds_raw)
                    if win_odds < 1.0:
                        errors.append(f"[FEED] Active Horse #{horse_no} has invalid WinOdds (< 1.0): {win_odds}")
                except ValueError:
                    errors.append(f"[FEED] Active Horse #{horse_no} has non-numeric WinOdds: {win_odds_raw}")
        elif status == "SCR":
            # Scratched runners should NOT broadcast live numeric odds
            if win_odds_raw is not None and win_odds_raw.upper() != "SCR":
                errors.append(
                    f"[FEED] Scratched Horse #{horse_no} still broadcasting WinOdds '{win_odds_raw}' (expected SCR or empty)"
                )

    if active_starters < 2:
        errors.append(f"[FEED] Race has fewer than 2 active starters ({active_starters})")

    return errors


def validate_odds_feed_file(file_path: str | Path) -> list[str]:
    content = Path(file_path).read_text(encoding="utf-8")
    return validate_odds_feed_xml(content)
