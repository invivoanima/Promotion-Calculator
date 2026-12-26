"""Daegu 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal
from .catalog import ITEM_BY_CODE
from .periods import period_notice, period_score_in_windows, record_year
from .policy import ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR
from .precision import ZERO, rounded

ISLAND_START = date(1967, 4, 1)
ISLAND_END = date(1997, 12, 31)
CENTER_START = date(2007, 9, 1)
GRADE_START = date(2009, 1, 1)
SPECIAL_EDUCATION_END = date(2004, 3, 1)


def _since(start, month_rate, day_rate):
    return [(start, ASSESSMENT_DATE, (month_rate, day_rate))]


PERIOD_WINDOWS = {
    "daegu_head": {"default": _since(date.min, "0.015", "0.0005")},
    "daegu_specialist": {"default": _since(date.min, "0.015", "0.0005")},
    "daegu_island_remote": {
        "grade_ga": [(ISLAND_START, ISLAND_END, ("0.025", "0.00083"))],
        "grade_na": [(ISLAND_START, ISLAND_END, ("0.0205", "0.00068"))],
        "grade_da": [(ISLAND_START, ISLAND_END, ("0.015", "0.0005"))],
        "grade_ra": [(ISLAND_START, ISLAND_END, ("0.0102", "0.00034"))],
        "center_ga": [(CENTER_START, ASSESSMENT_DATE, ("0.025", "0.00083"))],
        "center_na": [(CENTER_START, ASSESSMENT_DATE, ("0.0205", "0.00068"))],
        "center_da": [(CENTER_START, ASSESSMENT_DATE, ("0.015", "0.0005"))],
        "center_ra": [(CENTER_START, ASSESSMENT_DATE, ("0.0102", "0.00034"))],
    },
    "daegu_hansen_school": {"default": _since(date.min, "0.01", "0.00033")},
    "daegu_rural": {
        "until_2008": [(date(1996, 1, 1), date(2008, 12, 31), ("0.016", "0.00053"))],
        "grade_ga": [(GRADE_START, ASSESSMENT_DATE, ("0.016", "0.00053"))],
        "grade_na": [(GRADE_START, ASSESSMENT_DATE, ("0.022", "0.00073"))],
        "grade_da": [(GRADE_START, ASSESSMENT_DATE, ("0.028", "0.00093"))],
        "grade_ra": [(GRADE_START, ASSESSMENT_DATE, ("0.034", "0.00113"))],
    },
    "daegu_special_zone": {
        "until_2002": [(date(2002, 1, 1), date(2002, 12, 31), ("0.007", "0.00023"))],
        "until_2008": [(date(2003, 1, 1), date(2008, 12, 31), ("0.011", "0.00036"))],
        "grade_ga": [(GRADE_START, ASSESSMENT_DATE, ("0.007", "0.00023"))],
        "grade_na": [(GRADE_START, ASSESSMENT_DATE, ("0.009", "0.0003"))],
        "grade_da": [(GRADE_START, ASSESSMENT_DATE, ("0.011", "0.00036"))],
        "grade_ra": [(GRADE_START, ASSESSMENT_DATE, ("0.013", "0.00043"))],
    },
    "daegu_special_education": {
        "special_school": [(date.min, SPECIAL_EDUCATION_END, ("0.015", "0.0005"))],
        "special_class": [(date.min, SPECIAL_EDUCATION_END, ("0.0075", "0.00025"))],
    },
    "daegu_designated_school": {
        "research": _since(date.min, "0.007", "0.00023"),
        "practice_substitute": _since(date(2003, 3, 1), "0.01", "0.00033"),
        "practice_partner": _since(date(2004, 3, 1), "0.01", "0.00033"),
    },
    "daegu_dispatch": {
        "dispatch": _since(date(2002, 1, 1), "0.015", "0.0005"),
        "itinerant": _since(date(2003, 1, 1), "0.015", "0.0005"),
        "special_center": _since(date(2015, 9, 1), "0.015", "0.0005"),
        "wee": _since(date(2019, 9, 1), "0.015", "0.0005"),
    },
    "daegu_special_career": {
        "welfare_school": _since(date(2009, 1, 1), "0.005", "0.00016"),
        "school_improvement": [
            (date(2012, 3, 1), date(2016, 2, 29), ("0.005", "0.00016")),
            (date(2016, 3, 1), ASSESSMENT_DATE, ("0.007", "0.00023")),
        ],
        "rural_whole_school": [(date(2012, 3, 1), date(2019, 2, 28), ("0.003", "0.0001"))],
        "grade_6_homeroom": _since(date(2012, 3, 1), "0.003", "0.0001"),
        "youth": _since(date(2005, 3, 1), "0.002", "0.00006"),
        "future_school": _since(date(2015, 9, 1), "0.005", "0.00016"),
        "long_service": _since(date.min, "0.005", "0.00016"),
        "hub_school": _since(date(2025, 3, 1), "0.003", "0.0001"),
    },
}

# 예전 경력의 낮은 상한: (그 상한을 적용하는 마지막 날, 그때까지의 상한)
FORMER_CAPS = {
    "daegu_special_zone": [(date(2012, 2, 29), Decimal("0.84")), (date(2016, 2, 29), Decimal("1.26"))],
    "daegu_designated_school": [(date(2012, 2, 29), Decimal("0.84"))],
    "daegu_dispatch": [(date(2012, 2, 29), Decimal("0.5"))],
}
PRACTICE_PARTNER_YEAR_CAP = Decimal("0.04")
SPECIAL_CAREER_CAPS = {
    "welfare_school": Decimal("0.5"), "school_improvement": Decimal("0.3"), "rural_whole_school": Decimal("0.25"),
    "grade_6_homeroom": Decimal("0.25"), "youth": Decimal("0.15"), "future_school": Decimal("0.5"),
    "long_service": Decimal("0.3"), "hub_school": Decimal("0.15"),
}
CERTIFICATE_SCORES = {"level_1": Decimal("0.5"), "level_2": Decimal("0.34"), "level_3": Decimal("0.17")}
ACTIVITY_FIRST_YEAR = 2014
ACTIVITY_YEAR_SCORE = Decimal("0.024")


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    return PERIOD_WINDOWS[record.item_code].get(_variant(record), [])


def _score_between(records, start, end):
    score = ZERO
    for record in records:
        windows = [(max(first, start), min(last, end), rates) for first, last, rates in _windows(record)]
        score += period_score_in_windows(record, [window for window in windows if window[0] <= window[1]])
    return score


def _school_years(start, end):
    """Yield the part of each school year between the given dates."""
    while start <= end:
        next_year = date(start.year + (start.month >= 3), 3, 1)
        yield start, min(date.fromordinal(next_year.toordinal() - 1), end)
        start = next_year


def practice_partner_score(records, start=date(2004, 3, 1), end=ASSESSMENT_DATE):
    """교육실습 협력학교 is limited for each school year."""
    return sum((min(_score_between(records, first, last), PRACTICE_PARTNER_YEAR_CAP)
                for first, last in _school_years(max(start, date(2004, 3, 1)), end)), ZERO)


def score_with_former_caps(item_code, records):
    """Cap what had been earned by each earlier date before adding later periods."""
    partners = [record for record in records if _variant(record) == "practice_partner"]
    others = [record for record in records if _variant(record) != "practice_partner"]
    score, start = ZERO, date.min
    for end, cap in [*FORMER_CAPS[item_code], (ASSESSMENT_DATE, ITEM_BY_CODE[item_code]["max_score"])]:
        score += _score_between(others, start, end)
        if partners:
            score += practice_partner_score(partners, start, end)
        score, start = min(score, cap), date.fromordinal(end.toordinal() + 1)
    return score


def special_career_score(records):
    return sum((min(sum((record.calculated_score for record in records if _variant(record) == variant), ZERO), cap)
                for variant, cap in SPECIAL_CAREER_CAPS.items()), ZERO)


def calculate_record_score(record):
    code = record.item_code
    if code == "daegu_certificate":
        return rounded(CERTIFICATE_SCORES.get(_variant(record), ZERO))
    if code == "daegu_activity_award":
        return ACTIVITY_YEAR_SCORE if ACTIVITY_FIRST_YEAR <= record_year(record) <= ASSESSMENT_SCHOOL_YEAR else ZERO
    if _variant(record) == "practice_partner":
        return rounded(practice_partner_score([record]))
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code in FORMER_CAPS:
        score = score_with_former_caps(item_code, records)
    elif item_code == "daegu_special_career":
        score = special_career_score(records)
    elif item_code == "daegu_certificate":
        score = max((record.calculated_score for record in records), default=ZERO)
    elif item_code == "daegu_activity_award":
        score = ACTIVITY_YEAR_SCORE * len({record_year(record) for record in records if record.calculated_score})
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    if record.item_code == "daegu_certificate":
        best = max(records, key=lambda entry: entry.calculated_score)
        return "" if record is best else "자격증은 점수가 가장 높은 하나만 반영합니다."
    if record.item_code == "daegu_activity_award":
        if not record.calculated_score:
            return "2014학년도부터의 실적만 인정하므로 점수에 반영하지 않습니다."
        first = next(entry for entry in records if record_year(entry) == record_year(record))
        return "" if record is first else "한 학년도에 1건만 반영합니다."
    windows = _windows(record)
    if not windows:
        return "구분을 확인할 수 없어 점수에 반영하지 않습니다. 수정에서 구분을 다시 선택해주세요."
    return period_notice(record, windows[0][0], windows[-1][1])


def validate_input(item, cleaned):
    code = item["code"]
    if code in PERIOD_WINDOWS and cleaned.get("start_date") and cleaned.get("end_date"):
        windows = PERIOD_WINDOWS[code].get(cleaned.get("variant") or "default")
        if windows and (cleaned["end_date"] < windows[0][0] or cleaned["start_date"] > windows[-1][1]):
            return [("start_date", "인정 기간 밖입니다. 화면의 배점표와 안내에서 인정 기간을 확인해주세요.")]
    return []
