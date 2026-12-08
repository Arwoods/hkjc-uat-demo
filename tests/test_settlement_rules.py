"""
Module 2: Parameterized pytest Suite for HKJC Business & Settlement Rules
Loads Boundary Value Analysis (BVA) test data from test_data/bva_rules.json.
"""

import json
from decimal import Decimal
from pathlib import Path
import pytest

from src.settlement_engine import (
    calculate_losing_rebate,
    get_place_paying_positions,
    round_to_10_cents,
    settle_football_all_up,
    validate_flexi_bet,
)

DATA_PATH = Path(__file__).parent.parent / "test_data" / "bva_rules.json"
BVA_DATA = json.loads(DATA_PATH.read_text(encoding="utf-8"))


# --- REQ-HR-01: Place Pool Cutoff BVA ---
@pytest.mark.parametrize(
    "case",
    BVA_DATA["place_cutoff_bva"],
    ids=lambda c: c["id"],
)
def test_req_hr_01_place_pool_cutoffs(case):
    actual = get_place_paying_positions(case["starters"])
    assert actual == case["expected_positions"], case["note"]


def test_req_hr_01_place_pool_invalid_starters():
    with pytest.raises(ValueError):
        get_place_paying_positions(0)


# --- REQ-HR-02: Flexi Bet Unit Threshold BVA ---
@pytest.mark.parametrize(
    "case",
    BVA_DATA["flexi_bet_bva"],
    ids=lambda c: c["id"],
)
def test_req_hr_02_flexi_bet_thresholds(case):
    is_valid, _, msg = validate_flexi_bet(
        pool_code=case["pool"],
        total_bet_amount=Decimal(case["total"]),
        num_combinations=case["combos"],
    )
    assert is_valid is case["expected_valid"], f"{case['note']} | {msg}"


# --- REQ-HR-03: Losing Ticket Rebate BVA ---
@pytest.mark.parametrize(
    "case",
    BVA_DATA["rebate_bva"],
    ids=lambda c: c["id"],
)
def test_req_hr_03_losing_ticket_rebate(case):
    actual = calculate_losing_rebate(
        pool_code=case["pool"],
        total_stake=Decimal(case["stake"]),
        is_winning=case["is_winning"],
        is_outbound_commingling=case["commingling"],
        is_overseas=case["overseas"],
    )
    assert actual == Decimal(case["expected"]), case["note"]


# --- REQ-FB-01: Football All Up vs Same Game All Up (Void Leg Rule) ---
def test_req_fb_01_same_game_all_up_void_leg_full_refund():
    """In Same Game All Up, ANY void leg must refund the ENTIRE bet."""
    legs = [
        {"status": "WIN", "odds": "2.10"},
        {"status": "VOID", "odds": "3.50"},  # e.g., player did not start
        {"status": "WIN", "odds": "1.80"},
    ]
    result = settle_football_all_up(Decimal("100"), legs, is_same_game=True)
    assert result["outcome"] == "REFUND"
    assert result["payout"] == Decimal("100.00")


def test_req_fb_01_standard_all_up_void_leg_continues_at_1_00():
    """In Standard All Up, a void leg settles at odds 1.00 and remaining legs stay valid."""
    legs = [
        {"status": "WIN", "odds": "2.10"},
        {"status": "VOID", "odds": "3.50"},
        {"status": "WIN", "odds": "1.80"},
    ]
    # Expected payout = 100 * 2.10 * 1.00 * 1.80 = 378.00
    result = settle_football_all_up(Decimal("100"), legs, is_same_game=False)
    assert result["outcome"] == "WIN"
    assert result["payout"] == Decimal("378.00")


def test_req_fb_01_standard_all_up_losing_leg_pays_zero():
    legs = [
        {"status": "WIN", "odds": "2.10"},
        {"status": "LOSE", "odds": "1.90"},
    ]
    result = settle_football_all_up(Decimal("100"), legs, is_same_game=False)
    assert result["outcome"] == "LOSE"
    assert result["payout"] == Decimal("0.00")


# --- REQ-FIN-01: 10-Cent Dividend Rounding ---
@pytest.mark.parametrize(
    "case",
    BVA_DATA["rounding_10c"],
    ids=lambda c: c["id"],
)
def test_req_fin_01_dividend_10_cent_rounding(case):
    actual = round_to_10_cents(Decimal(case["raw"]))
    assert actual == Decimal(case["expected"])
