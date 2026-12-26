"""Jeonnam 2027 career rules."""

from decimal import Decimal
from calc.scoring.utils import period_months_days
from .periods import ASSESSMENT_DATE, assessed_period_score
from .precision import ZERO, FOUR_PLACES, THREE_PLACES, rounded


CAREER_RATES = {'base_ga': ('0.3555', '0.0118'),
 'base_na': ('0.3333', '0.0111'),
 'base_da': ('0.3111', '0.0103'),
 'excess_ga': ('0.1000', '0.0033'),
 'excess_na': ('0.0833', '0.0027'),
 'excess_da': ('0.0666', '0.0022')}

GRADE_LIMITS = {
    "base_ga": (180, Decimal("64")),
    "base_na": (180, Decimal("60")),
    "base_da": (180, Decimal("56")),
    "excess_ga": (60, Decimal("6")),
    "excess_na": (60, Decimal("5")),
    "excess_da": (60, Decimal("4")),
}


def calculate_record_score(record):
    rates = CAREER_RATES.get((record.input_data or {}).get("variant", "default"))
    return rounded(assessed_period_score(record, rates), FOUR_PLACES) if rates else ZERO


def career_grade_score(records, variant):
    """Score manually recognized periods of one grade; do not infer eligibility."""
    selected = [record for record in records if record.input_data.get("variant") == variant]
    limit_months, maximum = GRADE_LIMITS[variant]
    periods = [
        period_months_days(record.start_date, min(record.end_date, ASSESSMENT_DATE))
        for record in selected if record.start_date and record.end_date
    ]
    months = sum(months for months, _ in periods)
    days = sum(days for _, days in periods)
    if months + days // 30 >= limit_months:
        return maximum
    return min(sum((record.calculated_score for record in selected), ZERO), maximum)


def calculate_item_score(item_code, records):
    base = sum((career_grade_score(records, f"base_{grade}") for grade in ("ga", "na", "da")), ZERO)
    excess = sum((career_grade_score(records, f"excess_{grade}") for grade in ("ga", "na", "da")), ZERO)
    return rounded(min(base, Decimal("64")) + min(excess, Decimal("6")), THREE_PLACES)
