"""Jeonnam 2027 work rules."""

from decimal import Decimal
from itertools import combinations
from calc.scoring.utils import clamp
from .precision import THREE_PLACES, ZERO, rounded
from .catalog import CURRENT_RULE_YEAR

WEIGHTS = (Decimal("0.34"), Decimal("0.33"), Decimal("0.33"))


def weighted_score(records):
    """Weight records that are already ordered from the most recent year."""
    return sum((record.calculated_score * WEIGHTS[index] for index, record in enumerate(records)), ZERO)


def selected_work_performance_records(records):
    """Return the three years with the best weighted total among the five most recent recorded years."""
    best_by_year = {}
    for record in records:
        try:
            year = int((record.input_data or {}).get("year") or 0)
        except (TypeError, ValueError):
            continue
        if year <= 0:
            continue
        current = best_by_year.get(year)
        if current is None or record.calculated_score > current.calculated_score:
            best_by_year[year] = record

    latest_year = CURRENT_RULE_YEAR - 1
    recent_five_years = [
        year
        for year in range(latest_year, latest_year - 5, -1)
        if year in best_by_year
    ]
    recent_records = [best_by_year[year] for year in recent_five_years]
    if not recent_records:
        return []
    # The 34% weight can make a slightly lower recent score advantageous (manual p. 25).
    return list(max(combinations(recent_records, min(3, len(recent_records))), key=weighted_score))


def calculate_record_score(record):
    return rounded(clamp((record.input_data or {}).get("value"), upper="100"))


def calculate_item_score(item_code, records):
    # The roster score is rounded to three places (manual pp. 5, 25).
    return rounded(weighted_score(selected_work_performance_records(records)), THREE_PLACES)
