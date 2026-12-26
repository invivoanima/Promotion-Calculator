"""Jeonnam 2027 common bonus rules."""

from decimal import Decimal
from calc.scoring.utils import decimal_value
from .periods import ASSESSMENT_SCHOOL_YEAR, assessed_period_score, period_notice, record_year
from .precision import ZERO, rounded
from .catalog import ITEM_BY_CODE


PERIOD_RATES = {'common_research_school': {'default': ('0.018', '0.0006')},
 'common_foreign_institution': {'default': ('0.015', '0.0005')}}

FIRST_RECOGNIZED_YEAR = {"common_training_credit": 1998, "common_school_violence": 2013}


def in_recognized_years(record):
    year = record_year(record)
    return not year or FIRST_RECOGNIZED_YEAR[record.item_code] <= year <= ASSESSMENT_SCHOOL_YEAR


def record_notice(record):
    if record.item_code in PERIOD_RATES:
        return period_notice(record)
    if not in_recognized_years(record):
        first = FIRST_RECOGNIZED_YEAR[record.item_code]
        return f"2027년 평정은 {first}~{ASSESSMENT_SCHOOL_YEAR}학년도 실적까지 인정하므로 점수에 반영하지 않습니다."
    return ""


def common_training_credit_contributions(records):
    """Allocate the annual 0.08 and overall 0.8 caps to visible records."""
    records = list(records)
    ordered = sorted(
        enumerate(records),
        key=lambda pair: (
            int((pair[1].input_data or {}).get("year") or 0),
            -pair[0],
        ),
        reverse=True,
    )
    yearly_used = {}
    overall_used = ZERO
    contributions = {}
    for _, record in ordered:
        year = str((record.input_data or {}).get("year") or "")
        annual_remaining = max(Decimal("0.08") - yearly_used.get(year, ZERO), ZERO)
        overall_remaining = max(Decimal("0.8") - overall_used, ZERO)
        contribution = min(
            max(record.calculated_score, ZERO),
            annual_remaining,
            overall_remaining,
        )
        contributions[id(record)] = contribution
        yearly_used[year] = yearly_used.get(year, ZERO) + contribution
        overall_used += contribution
    return [(record, contributions.get(id(record), ZERO)) for record in records]


def calculate_record_score(record):
    data = record.input_data or {}
    if record.item_code in PERIOD_RATES:
        return rounded(assessed_period_score(record, PERIOD_RATES[record.item_code]["default"]))
    if not in_recognized_years(record):
        return ZERO
    if record.item_code == "common_training_credit":
        return rounded(decimal_value(data.get("value")) * Decimal("0.02"))
    return Decimal("0.1")


def calculate_item_score(item_code, records):
    if item_code == "common_training_credit":
        return rounded(sum((contribution for _, contribution in common_training_credit_contributions(records)), ZERO))
    if item_code == "common_school_violence":
        years = {str(r.input_data.get("year") or r.event_date or getattr(r, "guest_key", None) or r.id) for r in records if in_recognized_years(r)}
        return rounded(min(Decimal("0.1") * len(years), ITEM_BY_CODE[item_code]["max_score"]))
    return rounded(min(sum((record.calculated_score for record in records), ZERO), ITEM_BY_CODE[item_code]["max_score"]))
