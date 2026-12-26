"""Jeju 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal
from .catalog import ITEM_BY_CODE
from .periods import period_notice, period_score_in_windows
from .policy import ASSESSMENT_DATE
from .precision import ZERO, rounded

ISLAND_START = date(1967, 4, 1)
HEAD_START = date(1971, 3, 1)
SPECIAL_CLASS_RATE_CHANGE = date(1994, 9, 22)


def _activity(start, month_rate="0.01", day_rate="0.0003"):
    return [(start, ASSESSMENT_DATE, (month_rate, day_rate))]


PERIOD_WINDOWS = {
    # 상한이 바뀐 시기마다 나누어 계산함(HEAD_CAPS)
    "jeju_head": {"default": [
        (HEAD_START, date(1997, 12, 31), ("0.021", "0.0007")),
        (date(1998, 1, 1), date(2013, 2, 28), ("0.021", "0.0007")),
        (date(2013, 3, 1), ASSESSMENT_DATE, ("0.021", "0.0007")),
    ]},
    "jeju_specialist": {"default": [(date.min, ASSESSMENT_DATE, ("0.021", "0.0007"))]},
    "jeju_island_remote": {
        "jeju_a": [
            (date(1998, 1, 1), date(2011, 12, 31), ("0.050", "0.0017")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.035", "0.0012")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.025", "0.0008")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.017", "0.00054")),
        ],
        "jeju_b": [
            (date(1998, 1, 1), date(2011, 12, 31), ("0.040", "0.0013")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.030", "0.0010")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.022", "0.0007")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.015", "0.00048")),
        ],
        "jeju_c": [
            (date(1998, 1, 1), date(2011, 12, 31), ("0.035", "0.0012")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.025", "0.0008")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.017", "0.0005")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.011", "0.00035")),
        ],
        "jeju_d": [
            (date(1998, 1, 1), date(2011, 12, 31), ("0.030", "0.0010")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.020", "0.0007")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.014", "0.0004")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.009", "0.00029")),
        ],
        "jeju_e": [(date(1998, 1, 1), date(2011, 5, 31), ("0.025", "0.0008"))],
        "other_ga": [
            (date(1998, 1, 1), date(2013, 2, 28), ("0.042", "0.0014")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.025", "0.0008")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.017", "0.00054")),
        ],
        "other_na": [
            (date(1998, 1, 1), date(2013, 2, 28), ("0.034", "0.0011")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.022", "0.0007")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.015", "0.00048")),
        ],
        "other_da": [
            (date(1998, 1, 1), date(2013, 2, 28), ("0.025", "0.0008")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.017", "0.0005")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.011", "0.00035")),
        ],
        "other_ra": [
            (date(1998, 1, 1), date(2013, 2, 28), ("0.017", "0.0005")),
            (date(2013, 3, 1), date(2021, 2, 28), ("0.014", "0.0004")),
            (date(2021, 3, 1), ASSESSMENT_DATE, ("0.009", "0.00029")),
        ],
        "old_gap": [(ISLAND_START, date(1985, 12, 31), ("0.084", "0.0028"))],
        "old_eul": [(ISLAND_START, date(1985, 12, 31), ("0.059", "0.0019"))],
        "old_byeong": [(ISLAND_START, date(1985, 12, 31), ("0.034", "0.0011"))],
        "grade_ga": [(date(1986, 1, 1), date(1997, 12, 31), ("0.126", "0.0042"))],
        "grade_na": [(date(1986, 1, 1), date(1997, 12, 31), ("0.084", "0.0028"))],
        "grade_da": [(date(1986, 1, 1), date(1997, 12, 31), ("0.059", "0.0019"))],
        "grade_ra": [(date(1986, 1, 1), date(1997, 12, 31), ("0.034", "0.0011"))],
    },
    "jeju_special_education": {
        "hansen": [
            (date.min, date(2011, 12, 31), ("0.021", "0.0007")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.012", "0.0004")),
            (date(2013, 3, 1), ASSESSMENT_DATE, ("0.0067", "0.00022")),
        ],
        "special_school": [
            (date.min, date(2011, 12, 31), ("0.021", "0.0007")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.012", "0.0004")),
            (date(2013, 3, 1), date(2016, 2, 29), ("0.0067", "0.00022")),
        ],
        "special_class": [
            (date.min, date(1994, 9, 21), ("0.021", "0.0007")),
            (SPECIAL_CLASS_RATE_CHANGE, date(2011, 12, 31), ("0.0105", "0.00035")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.009", "0.0003")),
            (date(2013, 3, 1), date(2016, 2, 29), ("0.0042", "0.00014")),
        ],
        "inclusive": [
            (SPECIAL_CLASS_RATE_CHANGE, date(2011, 12, 31), ("0.0105", "0.00035")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.009", "0.0003")),
            (date(2013, 3, 1), date(2016, 2, 29), ("0.0042", "0.00014")),
        ],
        "support_center": [
            (date.min, date(2011, 12, 31), ("0.0105", "0.00035")),
            (date(2012, 1, 1), date(2013, 2, 28), ("0.009", "0.0003")),
            (date(2013, 3, 1), ASSESSMENT_DATE, ("0.012", "0.0004")),
        ],
    },
    "jeju_designated_school": {"default": _activity(date(1974, 7, 1))},
    "jeju_activity": {
        "practice_partner": _activity(date(2003, 5, 1)),
        "practice_substitute": _activity(date(2003, 3, 1)),
        "concurrent": _activity(date(2001, 3, 1)),
        "gifted": _activity(date(2002, 3, 1)),
        "supervision_material": _activity(date(2002, 3, 1)),
        "hospital_school": _activity(date(2011, 3, 1)),
        "class_support": _activity(date(2016, 9, 1)),
        "best_english": _activity(date(2017, 3, 1)),
        "fixed_term_researcher": _activity(date(2025, 3, 1), "0.04", "0.0013"),
    },
}

# 각 시기가 끝날 때까지 쌓인 보직교사 점수의 상한
HEAD_CAPS = (Decimal("1.25"), Decimal("1.75"), Decimal("2"))
ACTIVITY_CAPS = {
    "practice_partner": Decimal("1.25"), "practice_substitute": Decimal("1.25"), "concurrent": Decimal("1.25"),
    "gifted": Decimal("0.75"), "supervision_material": Decimal("1.25"), "hospital_school": Decimal("1.25"),
    "class_support": Decimal("0.75"), "best_english": Decimal("0.75"), "fixed_term_researcher": Decimal("0.96"),
}
# 2012.1.1.부터 교육실습 협력학교는 한 학년도에 6개월까지만 인정
PARTNER_LIMIT_START = date(2012, 1, 1)
PARTNER_YEAR_CAP = Decimal("0.06")
CHILDREN_SCORES = {"three": Decimal("0.002"), "four": Decimal("0.004"), "five_or_more": Decimal("0.006")}


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    windows = PERIOD_WINDOWS[record.item_code].get(_variant(record), [])
    if (record.item_code == "jeju_special_education" and _variant(record) == "special_class"
            and record.start_date and record.start_date < SPECIAL_CLASS_RATE_CHANGE):
        # 1994.9.22. 당시 담당하고 있던 교원은 1995.2.28.까지 종전 배점을 적용
        return [(date.min, date(1995, 2, 28), windows[0][2]), (date(1995, 3, 1), *windows[1][1:]), *windows[2:]]
    return windows


def head_score(records):
    score = ZERO
    for window, cap in zip(PERIOD_WINDOWS["jeju_head"]["default"], HEAD_CAPS):
        score += sum((period_score_in_windows(record, [window]) for record in records), ZERO)
        score = min(score, cap)
    return score


def _school_years(start):
    """Yield each school year from the given date to the assessment date."""
    while start <= ASSESSMENT_DATE:
        next_year = date(start.year + (start.month >= 3), 3, 1)
        yield start, date.fromordinal(next_year.toordinal() - 1)
        start = next_year


def practice_partner_score(records):
    start, end, rates = PERIOD_WINDOWS["jeju_activity"]["practice_partner"][0]
    before = (start, date(2011, 12, 31), rates)
    score = sum((period_score_in_windows(record, [before]) for record in records), ZERO)
    for first, last in _school_years(PARTNER_LIMIT_START):
        year_score = sum((period_score_in_windows(record, [(first, last, rates)]) for record in records), ZERO)
        score += min(year_score, PARTNER_YEAR_CAP)
    return score


def activity_score(records):
    score = ZERO
    for variant, cap in ACTIVITY_CAPS.items():
        entries = [record for record in records if _variant(record) == variant]
        if variant == "practice_partner":
            variant_score = practice_partner_score(entries)
        else:
            variant_score = sum((record.calculated_score for record in entries), ZERO)
        score += min(variant_score, cap)
    return score


def calculate_record_score(record):
    if record.item_code == "jeju_children":
        return rounded(CHILDREN_SCORES.get(_variant(record), ZERO))
    if record.item_code == "jeju_activity" and _variant(record) == "practice_partner":
        return rounded(practice_partner_score([record]))
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code == "jeju_head":
        score = head_score(records)
    elif item_code == "jeju_activity":
        score = activity_score(records)
    elif item_code == "jeju_children":
        score = max((record.calculated_score for record in records), default=ZERO)
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    if record.item_code == "jeju_children":
        best = max(records, key=lambda entry: entry.calculated_score)
        return "" if record is best else "점수가 가장 높은 기록 하나만 반영합니다."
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
