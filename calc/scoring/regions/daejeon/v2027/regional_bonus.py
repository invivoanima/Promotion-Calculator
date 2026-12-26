"""Daejeon 2027 regional bonus rules (편람 Ⅳ장 6. 선택가산점 1~9번)."""
from datetime import date
from decimal import Decimal
from .catalog import ITEM_BY_CODE
from .periods import event_notice, is_after_assessment, period_notice, period_score_in_windows
from .policy import ASSESSMENT_DATE
from .precision import ZERO, rounded

ERA_START = date(1998, 1, 1)
BEFORE_1998 = date(1997, 12, 31)


def _around_1998(rates, start=date.min, end=ASSESSMENT_DATE):
    """Same rate on both sides of 1998.1.1., where separate limits begin."""
    return [(start, BEFORE_1998, rates), (ERA_START, end, rates)]


SPECIAL_END = date(2004, 2, 29)
SPECIAL_CLASS_RATE = ("0.0105", "0.00035")
SPECIAL_CLASS_CHANGE = date(1994, 9, 22)
# 1994.9.22. 이전부터 특수학급을 담당한 경력은 1995.2.28.까지 종전 배점
EARLY_SPECIAL_CLASS_WINDOWS = [
    (date.min, date(1995, 2, 28), ("0.021", "0.0007")),
    (date(1995, 3, 1), BEFORE_1998, SPECIAL_CLASS_RATE),
    (ERA_START, SPECIAL_END, SPECIAL_CLASS_RATE),
]

PERIOD_WINDOWS = {
    "daejeon_island_remote": {
        "grade_ga": _around_1998(("0.042", "0.0014")),
        "grade_na": _around_1998(("0.034", "0.00113")),
        "grade_da": _around_1998(("0.025", "0.00083")),
        "grade_ra": _around_1998(("0.017", "0.00057")),
    },
    "daejeon_hansen": {"default": [(date.min, ASSESSMENT_DATE, ("0.021", "0.0007"))]},
    "daejeon_special_education": {
        "special_school": _around_1998(("0.021", "0.0007"), end=SPECIAL_END),
        "special_class": _around_1998(SPECIAL_CLASS_RATE, end=SPECIAL_END),
    },
    "daejeon_leadership": {
        "head_teacher": _around_1998(("0.021", "0.0007"), start=date(1971, 1, 25)),
        "neulbom_head": [(date(2025, 3, 1), ASSESSMENT_DATE, ("0.021", "0.0007"))],
    },
    "daejeon_education_specialist": {"default": [
        (date.min, date(2025, 2, 28), ("0.021", "0.0007")),
        (date(2025, 3, 1), ASSESSMENT_DATE, ("0.0075", "0.00025")),
    ]},
    "daejeon_rural": {"default": [(date(2002, 1, 1), ASSESSMENT_DATE, ("0.01", "0.00033"))]},
    "daejeon_designated_research": {
        "superintendent": [(date(1973, 1, 1), ASSESSMENT_DATE, ("0.01", "0.00033"))],
        "attached_school": [
            (date.min, date(2005, 2, 28), ("0.018", "0.0006")),
            (date(2005, 3, 1), ASSESSMENT_DATE, ("0.01", "0.00033")),
        ],
        "marine_center": [(date(2006, 3, 1), ASSESSMENT_DATE, ("0.018", "0.0006"))],
        "institute": [(date(2009, 3, 1), ASSESSMENT_DATE, ("0.01", "0.0003"))],
        "early_childhood": [(date(2014, 3, 1), ASSESSMENT_DATE, ("0.01", "0.0003"))],
        "career_center": [(date(2026, 3, 1), ASSESSMENT_DATE, ("0.01", "0.0003"))],
        "special_center": [(date(2015, 3, 1), ASSESSMENT_DATE, ("0.01", "0.0003"))],
    },
}
# (1997.12.31. 이전 취득분 상한, 1998.1.1. 이후 취득분 상한)
ERA_CAPS = {
    "daejeon_island_remote": (Decimal("2"), Decimal("0.612")),
    "daejeon_special_education": (Decimal("1.25"), Decimal("0.625")),
    # 1997.12.31. 이전 보직교사 경력은 5년(60개월)까지
    "daejeon_leadership": (Decimal("0.021") * 60, None),
}
# 특수교육지원센터 순회교육 등은 5년(60개월)까지
SPECIAL_CENTER_CAP = Decimal("0.01") * 60

ACHIEVEMENT_SCORES = {
    "daejeon_it_certificate": {"level_1": "0.75", "level_2": "0.5"},
    "daejeon_lesson_contest": {"grade_1": "0.1", "grade_2": "0.075", "grade_3": "0.05"},
}
LESSON_CONTEST_START = date(2002, 1, 1)
LESSON_CONTEST_END = SPECIAL_END


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    if (
        record.item_code == "daejeon_special_education" and _variant(record) == "special_class"
        and record.start_date and record.start_date < SPECIAL_CLASS_CHANGE
    ):
        return EARLY_SPECIAL_CLASS_WINDOWS
    return PERIOD_WINDOWS[record.item_code].get(_variant(record), [])


def in_contest_period(day):
    return bool(day) and LESSON_CONTEST_START <= day <= LESSON_CONTEST_END


def calculate_record_score(record):
    if record.item_code in PERIOD_WINDOWS:
        return rounded(period_score_in_windows(record, _windows(record)))
    if is_after_assessment(record.event_date):
        return ZERO
    if record.item_code == "daejeon_lesson_contest" and not in_contest_period(record.event_date):
        return ZERO
    return rounded(Decimal(ACHIEVEMENT_SCORES[record.item_code].get(_variant(record), "0")))


def _capped(score, cap):
    return score if cap is None else min(score, cap)


def _era_score(records, *, before):
    return sum((
        period_score_in_windows(record, [
            window for window in _windows(record) if (window[1] <= BEFORE_1998) == before
        ]) for record in records
    ), ZERO)


def calculate_item_score(item_code, records):
    if item_code in ERA_CAPS:
        before_cap, after_cap = ERA_CAPS[item_code]
        score = _capped(_era_score(records, before=True), before_cap) + _capped(_era_score(records, before=False), after_cap)
    elif item_code == "daejeon_designated_research":
        center = sum((r.calculated_score for r in records if _variant(r) == "special_center"), ZERO)
        others = sum((r.calculated_score for r in records if _variant(r) != "special_center"), ZERO)
        score = min(center, SPECIAL_CENTER_CAP) + others
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    if record.item_code in PERIOD_WINDOWS:
        windows = _windows(record)
        if not windows:
            return "구분을 확인할 수 없어 점수에 반영하지 않습니다. 수정에서 구분을 다시 선택해주세요."
        return period_notice(record, windows[0][0], windows[-1][1])
    message = event_notice(record)
    if not message and record.item_code == "daejeon_lesson_contest" and not in_contest_period(record.event_date):
        return "2002.1.1.~2004.2.29. 대회만 이 항목에서 인정합니다. 그 밖의 입상실적은 연수성적의 연구실적에 입력해주세요."
    return message


def validate_input(item, cleaned):
    code = item["code"]
    if code == "daejeon_lesson_contest" and cleaned.get("event_date") and not in_contest_period(cleaned["event_date"]):
        return [("event_date", "2002.1.1.부터 2004.2.29.까지의 대회만 인정됩니다. 그 밖의 대회는 연구실적에 입력해주세요.")]
    if code in PERIOD_WINDOWS and cleaned.get("start_date") and cleaned.get("end_date"):
        windows = PERIOD_WINDOWS[code].get(cleaned.get("variant") or "default")
        if windows and (cleaned["end_date"] < windows[0][0] or cleaned["start_date"] > windows[-1][1]):
            return [("start_date", "선택한 구분의 인정 기간 밖입니다. 아래 배점표의 인정 기간을 확인해주세요.")]
    return []
