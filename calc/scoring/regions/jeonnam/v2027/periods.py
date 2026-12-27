"""Jeonnam 2027 recognized periods shared by career and bonus rules."""

from copy import copy
from datetime import date

from calc.scoring.utils import period_score as _period_score
from .precision import ZERO


ASSESSMENT_DATE = date(2027, 2, 28)
ASSESSMENT_SCHOOL_YEAR = 2026


def period_score_in_windows(record, windows):
    """Split recognized periods at local rate boundaries without changing inputs."""
    if not record.start_date or not record.end_date:
        return ZERO
    score = ZERO
    for start, end, rates in windows:
        period = copy(record)
        period.start_date = max(record.start_date, start)
        period.end_date = min(record.end_date, end)
        if period.start_date <= period.end_date:
            score += _period_score(period, rates)
    return score


def assessed_period_score(record, rates, start=date.min):
    """Score one period, ignoring days after the assessment date or before start."""
    return period_score_in_windows(record, [(start, ASSESSMENT_DATE, rates)])


def is_after_assessment(day):
    return bool(day) and day > ASSESSMENT_DATE


def record_year(record):
    try:
        return int((record.input_data or {}).get("year") or 0)
    except (TypeError, ValueError):
        return 0


def _label(day):
    return f"{day.year}.{day.month}.{day.day}."


def period_notice(record, start=None, end=None):
    """Explain which part of a saved period is outside the recognized dates."""
    messages = []
    if start and record.start_date and record.start_date < start:
        messages.append(f"{_label(start)} 이전 기간은 인정 기간이 아니어서 점수에 반영하지 않습니다.")
    if end and end < ASSESSMENT_DATE:
        if record.end_date and record.end_date > end:
            messages.append(f"{_label(end)} 이후 기간은 인정 기간이 아니어서 점수에 반영하지 않습니다.")
    elif is_after_assessment(record.end_date):
        messages.append("평정 기준일(2027.2.28.) 이후 기간은 이번 평정 점수에 반영하지 않습니다.")
    return " ".join(messages)


def event_notice(record, start=None, end=None):
    """Explain why a dated achievement is outside the recognized dates."""
    if is_after_assessment(record.event_date):
        return "평정 기준일(2027.2.28.) 이후 실적이라서 이번 평정 점수에 반영하지 않습니다."
    if start and record.event_date and record.event_date < start:
        return f"{_label(start)} 이전 실적은 인정 기간이 아니어서 점수에 반영하지 않습니다."
    if end and record.event_date and record.event_date > end:
        return f"{_label(end)} 이후 실적은 인정 기간이 아니어서 점수에 반영하지 않습니다."
    return ""
