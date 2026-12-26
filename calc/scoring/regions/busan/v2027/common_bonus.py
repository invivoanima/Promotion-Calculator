"""Busan 2027 common bonus rules, including annual and overall limits."""
from datetime import date
from decimal import Decimal
from calc.scoring.utils import clamp
from .catalog import ITEM_BY_CODE
from .periods import period_notice, period_score_in_windows, record_year
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, FORMER_TRAINING_CREDIT_ANNUAL_CAP, FORMER_TRAINING_CREDIT_LAST_YEAR,
    TRAINING_CREDIT_ANNUAL_CAP, TRAINING_CREDIT_RATE, TRAINING_CREDIT_TOTAL_CAP,
)
from .precision import ZERO, rounded

PERIOD_WINDOWS = {
    "common_research_school": (date.min, ASSESSMENT_DATE, ("0.018", "0.0006")),
    "common_foreign_institution": (date.min, ASSESSMENT_DATE, ("0.015", "0.0005")),
}
FIRST_RECOGNIZED_YEAR = {"common_training_credit": 1998, "common_school_violence": 2013}
SCHOOL_VIOLENCE_SCORE = Decimal("0.1")


def in_recognized_years(record):
    return FIRST_RECOGNIZED_YEAR[record.item_code] <= record_year(record) <= ASSESSMENT_SCHOOL_YEAR


def training_credit_annual_cap(year):
    return FORMER_TRAINING_CREDIT_ANNUAL_CAP if year <= FORMER_TRAINING_CREDIT_LAST_YEAR else TRAINING_CREDIT_ANNUAL_CAP


def common_training_credit_contributions(records):
    """Allocate the annual and overall limits to visible records, newest year first."""
    records = list(records)
    ordered = sorted(enumerate(records), key=lambda pair: (record_year(pair[1]), -pair[0]), reverse=True)
    yearly_used = {}
    overall_used = ZERO
    contributions = {}
    for _, record in ordered:
        year = record_year(record)
        contribution = min(
            max(record.calculated_score, ZERO),
            training_credit_annual_cap(year) - yearly_used.get(year, ZERO),
            TRAINING_CREDIT_TOTAL_CAP - overall_used,
        )
        contributions[id(record)] = contribution
        yearly_used[year] = yearly_used.get(year, ZERO) + contribution
        overall_used += contribution
    return [(record, contributions[id(record)]) for record in records]


def calculate_record_score(record):
    if record.item_code in PERIOD_WINDOWS:
        return rounded(period_score_in_windows(record, [PERIOD_WINDOWS[record.item_code]]))
    if not in_recognized_years(record):
        return ZERO
    if record.item_code == "common_training_credit":
        return rounded(clamp((record.input_data or {}).get("value")) * TRAINING_CREDIT_RATE)
    return SCHOOL_VIOLENCE_SCORE


def calculate_item_score(item_code, records):
    if item_code == "common_training_credit":
        return rounded(sum((contribution for _, contribution in common_training_credit_contributions(records)), ZERO))
    if item_code == "common_school_violence":
        years = {record_year(record) for record in records if in_recognized_years(record)}
        score = SCHOOL_VIOLENCE_SCORE * len(years)
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    if record.item_code in PERIOD_WINDOWS:
        return period_notice(record, PERIOD_WINDOWS[record.item_code][0])
    if not in_recognized_years(record):
        first = FIRST_RECOGNIZED_YEAR[record.item_code]
        return f"2027년 평정은 {first}~{ASSESSMENT_SCHOOL_YEAR}학년도 실적까지 인정하므로 점수에 반영하지 않습니다."
    return ""
