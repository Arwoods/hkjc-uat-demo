"""
Module 2: Deterministic HKJC Betting Business-Rule & Settlement Engine
Uses Python's Decimal (never binary float) to guarantee exact 10-cent financial math.
"""

from decimal import Decimal, ROUND_HALF_UP

REBATE_ELIGIBLE_POOLS = {"WIN", "PLA", "QIN", "QPL"}


def round_to_10_cents(amount: Decimal) -> Decimal:
    """
    REQ-FIN-01: HKJC dividends are rounded to the nearest 10 cents (HK$0.10).
    Uses ROUND_HALF_UP on Decimal to avoid binary floating-point rounding bugs.
    """
    return amount.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP).quantize(Decimal("0.01"))


def get_place_paying_positions(active_starters: int) -> int:
    """
    REQ-HR-01: HKJC Horse Racing Place pool cutoff rule.
    - 1-3 starters: 0 (Place pool not offered)
    - 4-6 starters: 2 (1st and 2nd pay)
    - 7+ starters:  3 (1st, 2nd, and 3rd pay)
    """
    if active_starters < 1:
        raise ValueError(f"active_starters must be >= 1, got {active_starters}")
    if active_starters <= 3:
        return 0
    if active_starters <= 6:
        return 2
    return 3


def validate_flexi_bet(
    pool_code: str,
    total_bet_amount: Decimal,
    num_combinations: int,
) -> tuple[bool, Decimal, str]:
    """
    REQ-HR-02: HKJC Flexi Bet minimum unit thresholds.
    - Standard ticket >= $100: min $1 per combination.
    - Quartet (QTT) ticket $24 to <$100: min $1 per combination.
    - Otherwise (ticket < $100): min $10 per combination.
    Returns: (is_valid, unit_bet, message)
    """
    if num_combinations < 1:
        return False, Decimal("0"), "num_combinations must be >= 1"
    if total_bet_amount <= 0:
        return False, Decimal("0"), "total_bet_amount must be > 0"

    unit_bet = total_bet_amount / Decimal(num_combinations)

    if total_bet_amount >= Decimal("100"):
        min_unit = Decimal("1")
    elif pool_code == "QTT" and total_bet_amount >= Decimal("24"):
        min_unit = Decimal("1")
    else:
        min_unit = Decimal("10")

    if unit_bet < min_unit:
        return (
            False,
            unit_bet,
            f"Unit bet ${unit_bet:.2f} is below minimum ${min_unit} for {pool_code} (total ${total_bet_amount})",
        )

    return True, unit_bet, "OK"


def calculate_losing_rebate(
    pool_code: str,
    total_stake: Decimal,
    is_winning: bool,
    is_outbound_commingling: bool = False,
    is_overseas: bool = False,
) -> Decimal:
    """
    REQ-HR-03: HKJC Losing Ticket Rebate.
    - Eligible pools: WIN, PLA, QIN, QPL.
    - Ticket must be a losing ticket with total_stake >= $10,000.
    - Outbound commingling pools are excluded.
    - Rate: 10% for local races, 6% for overseas (non-outbound-commingling) races.
    """
    if is_winning or is_outbound_commingling:
        return Decimal("0.00")
    if pool_code not in REBATE_ELIGIBLE_POOLS:
        return Decimal("0.00")
    if total_stake < Decimal("10000"):
        return Decimal("0.00")

    rate = Decimal("0.06") if is_overseas else Decimal("0.10")
    return round_to_10_cents(total_stake * rate)


def settle_football_all_up(
    stake: Decimal,
    legs: list[dict],
    is_same_game: bool = False,
) -> dict:
    """
    REQ-FB-01: Football All Up vs. Same Game All Up (SGAU) settlement.
    Each leg dict: {"status": "WIN" | "LOSE" | "VOID", "odds": "1.85"}
    - Same Game All Up: if ANY leg is VOID -> entire bet is REFUNDED.
    - Standard All Up:  VOID leg settles at odds 1.00; remaining legs stay active.
    """
    if not legs:
        raise ValueError("All Up bet must have at least 1 leg")

    statuses = [leg["status"] for leg in legs]

    if is_same_game:
        if "VOID" in statuses:
            return {"outcome": "REFUND", "payout": round_to_10_cents(stake)}
        if "LOSE" in statuses:
            return {"outcome": "LOSE", "payout": Decimal("0.00")}

        combined_odds = Decimal("1")
        for leg in legs:
            combined_odds *= Decimal(str(leg["odds"]))
        return {"outcome": "WIN", "payout": round_to_10_cents(stake * combined_odds)}

    # Standard All Up
    if "LOSE" in statuses:
        return {"outcome": "LOSE", "payout": Decimal("0.00")}

    if all(s == "VOID" for s in statuses):
        return {"outcome": "REFUND", "payout": round_to_10_cents(stake)}

    combined_odds = Decimal("1")
    for leg in legs:
        leg_odds = Decimal("1.00") if leg["status"] == "VOID" else Decimal(str(leg["odds"]))
        combined_odds *= leg_odds

    return {"outcome": "WIN", "payout": round_to_10_cents(stake * combined_odds)}
