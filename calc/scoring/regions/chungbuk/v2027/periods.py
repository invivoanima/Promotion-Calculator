"""Chungbuk 2027 recognized periods shared by career and bonus rules."""

from copy import copy
from datetime import date

from calc.scoring.utils import period_score
from .policy import ASSESSMENT_DATE
from .precision import ZERO


def period_score_in_windows(record, windows):
    """Split a period at rate boundaries without changing the saved dates."""
    if not record.start_date or not record.end_date:
        return ZERO
    score = ZERO
    for start, end, rates in windows:
        period = copy(record)
        period.start_date = max(record.start_date, start)
        period.end_date = min(record.end_date, end, ASSESSMENT_DATE)
        if period.start_date <= period.end_date:
            score += period_score(period, rates)
    return score


def is_after_assessment(day):
    return bool(day) and day > ASSESSMENT_DATE


def record_year(record):
    try:
        return int((record.input_data or {}).get("year") or 0)
    except (TypeError, ValueError):
        return 0


def assessment_year(day):
    """The manual counts calendar years to 2015, then 2016.1.1.~2017.2.28. as 2016."""
    if day <= date(2015, 12, 31):
        return day.year
    if day <= date(2017, 2, 28):
        return 2016
    return day.year if day.month >= 3 else day.year - 1


def _label(day):
    return f"{day.year}.{day.month}.{day.day}."


def period_notice(record, start=date.min, end=ASSESSMENT_DATE):
    """Explain which part of a saved period is outside the recognized dates."""
    messages = []
    if record.start_date and record.start_date < start:
        messages.append(f"{_label(start)} 이전 기간은 인정 기간이 아니어서 점수에 반영하지 않습니다.")
    if record.end_date and record.end_date > end:
        if end < ASSESSMENT_DATE:
            messages.append(f"{_label(end)} 이후 기간은 인정 기간이 아니어서 점수에 반영하지 않습니다.")
        else:
            messages.append(f"평정 기준일({_label(end)}) 이후 기간은 이번 평정 점수에 반영하지 않습니다.")
    return " ".join(messages)


def event_notice(record):
    if is_after_assessment(record.event_date):
        return f"평정 기준일({_label(ASSESSMENT_DATE)}) 이후 실적이라서 이번 평정 점수에 반영하지 않습니다."
    return ""
