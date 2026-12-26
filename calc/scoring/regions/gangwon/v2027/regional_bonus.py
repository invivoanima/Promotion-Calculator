"""Gangwon 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal
from .catalog import ITEM_BY_CODE
from .periods import period_notice, period_score_in_windows
from .policy import ASSESSMENT_DATE
from .precision import ZERO, rounded

ISLAND_START = date(1967, 4, 1)
RURAL_GRADE_START = date(2005, 3, 1)
FORMER_END = date(1997, 12, 31)
RATE_CHANGE_2023 = date(2023, 3, 1)


def _town_2004(month_rate, day_rate):
    return [(date(2004, 1, 1), date(2005, 2, 28), (month_rate, day_rate))]


PERIOD_WINDOWS = {
    "gangwon_island_remote": {
        "grade_ga": [(ISLAND_START, ASSESSMENT_DATE, ("0.054", "0.0018"))],
        "grade_na": [(ISLAND_START, ASSESSMENT_DATE, ("0.044", "0.00146"))],
        "grade_da": [(ISLAND_START, ASSESSMENT_DATE, ("0.032", "0.00106"))],
        "grade_ra": [(ISLAND_START, ASSESSMENT_DATE, ("0.022", "0.00073"))],
    },
    "gangwon_rural": {
        "until_2003": [(date(1995, 3, 1), date(2003, 12, 31), ("0.0095", "0.00031"))],
        "city_town": _town_2004("0.0095", "0.00031"),
        "county_town": _town_2004("0.0125", "0.00041"),
        "county_village": _town_2004("0.016", "0.00053"),
        "grade_ga": [(RURAL_GRADE_START, ASSESSMENT_DATE, ("0.016", "0.00053"))],
        "grade_na": [(RURAL_GRADE_START, ASSESSMENT_DATE, ("0.0145", "0.00048"))],
        "grade_da": [(RURAL_GRADE_START, ASSESSMENT_DATE, ("0.0135", "0.00045"))],
        "grade_ra": [(RURAL_GRADE_START, ASSESSMENT_DATE, ("0.012", "0.0004"))],
    },
    # 1997.12.31.까지의 경력에는 별도 상한이 있어 두 기간으로 나눔
    "gangwon_head": {"default": [
        (date(1971, 1, 25), FORMER_END, ("0.0135", "0.00045")),
        (date(1998, 1, 1), ASSESSMENT_DATE, ("0.0135", "0.00045")),
    ]},
    "gangwon_specialist": {"default": [(date.min, ASSESSMENT_DATE, ("0.0135", "0.00045"))]},
    "gangwon_hansen_school": {"default": [(date.min, ASSESSMENT_DATE, ("0.0135", "0.00045"))]},
    "gangwon_special_education": {
        "special_school": [
            (date.min, date(2023, 2, 28), ("0.0135", "0.00045")),
            (RATE_CHANGE_2023, ASSESSMENT_DATE, ("0.011", "0.00036")),
        ],
        "special_class": [
            (date.min, date(1994, 9, 21), ("0.0135", "0.00045")),
            (date(1994, 9, 22), date(2023, 2, 28), ("0.0068", "0.00022")),
            (RATE_CHANGE_2023, ASSESSMENT_DATE, ("0.003", "0.0001")),
        ],
        "support_center": [(RATE_CHANGE_2023, ASSESSMENT_DATE, ("0.0089", "0.00029"))],
    },
    "gangwon_designated_school": {"default": [(date(1974, 7, 1), ASSESSMENT_DATE, ("0.01", "0.00033"))]},
    "gangwon_other_career": {
        "island_after_cap": [
            (date(2002, 1, 1), date(2005, 2, 28), ("0.0095", "0.00031")),
            (date(2005, 3, 1), date(2023, 2, 28), ("0.012", "0.0004")),
        ],
        "district_research": [(date(2002, 3, 1), ASSESSMENT_DATE, ("0.005", "0.00016"))],
        "teaching_practice": [(date(2004, 3, 1), ASSESSMENT_DATE, ("0.0052", "0.00017"))],
        "youth": [
            (date(2007, 3, 1), date(2014, 2, 28), ("0.0034", "0")),
            (date(2024, 3, 1), ASSESSMENT_DATE, ("0.0034", "0")),
        ],
        "acting_academic_head": [(date(2009, 3, 1), ASSESSMENT_DATE, ("0.0034", "0.00011"))],
        "gifted": [(date(2010, 9, 1), date(2014, 2, 28), ("0.005", "0.00016"))],
        "invited": [(date(2010, 9, 1), date(2014, 2, 28), ("0.015", "0.0005"))],
        "neulbom": [(date(2025, 3, 1), ASSESSMENT_DATE, ("0.0034", "0.00011"))],
    },
}

HEAD_FORMER_CAP = Decimal("0.79")
SUPPORT_CENTER_CAP = Decimal("0.32")
SPECIAL_CLASS_CAP_SINCE_2023 = Decimal("0.28")

OTHER_CAREER_CAPS = {
    "island_after_cap": Decimal("0.32"), "district_research": Decimal("0.5"), "teaching_practice": Decimal("0.32"),
    "youth": Decimal("0.32"), "acting_academic_head": Decimal("0.32"), "gifted": Decimal("0.5"),
    "invited": Decimal("0.95"), "neulbom": Decimal("0.32"),
}
# 배려학교 초빙교사는 농어촌학교와, 늘봄지원실장은 보직교사·교육전문직원과 합하여 적용
INVITED_WITH_RURAL_CAP = Decimal("0.95")
NEULBOM_WITH_LEADERSHIP_CAP = Decimal("1.11")

CERTIFICATE_SCORES = {"level_1": Decimal("0.47"), "level_2": Decimal("0.32")}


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


def head_score(records):
    """Cap the periods up to 1997.12.31. before adding the later ones."""
    return min(_score_between(records, date.min, FORMER_END), HEAD_FORMER_CAP) + _score_between(
        records, date(1998, 1, 1), ASSESSMENT_DATE)


def special_education_score(records):
    schools = [record for record in records if _variant(record) == "special_school"]
    classes = [record for record in records if _variant(record) == "special_class"]
    centers = [record for record in records if _variant(record) == "support_center"]
    return (_score_between(schools, date.min, ASSESSMENT_DATE)
            + _score_between(classes, date.min, date(2023, 2, 28))
            + min(_score_between(classes, RATE_CHANGE_2023, ASSESSMENT_DATE), SPECIAL_CLASS_CAP_SINCE_2023)
            + min(_score_between(centers, RATE_CHANGE_2023, ASSESSMENT_DATE), SUPPORT_CENTER_CAP))


def other_career_score(records, rural=ZERO, leadership=ZERO):
    """Apply the limit of each kind, including the ones shared with other items."""
    caps = {
        **OTHER_CAREER_CAPS,
        "invited": max(INVITED_WITH_RURAL_CAP - rural, ZERO),
        "neulbom": min(OTHER_CAREER_CAPS["neulbom"], max(NEULBOM_WITH_LEADERSHIP_CAP - leadership, ZERO)),
    }
    score = sum((min(sum((record.calculated_score for record in records if _variant(record) == variant), ZERO), cap)
                 for variant, cap in caps.items()), ZERO)
    return rounded(min(score, ITEM_BY_CODE["gangwon_other_career"]["max_score"]))


def calculate_record_score(record):
    if record.item_code == "gangwon_certificate":
        return rounded(CERTIFICATE_SCORES.get(_variant(record), ZERO))
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code == "gangwon_head":
        score = head_score(records)
    elif item_code == "gangwon_special_education":
        score = special_education_score(records)
    elif item_code == "gangwon_other_career":
        score = other_career_score(records)
    elif item_code == "gangwon_certificate":
        score = max((record.calculated_score for record in records), default=ZERO)
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    if record.item_code == "gangwon_certificate":
        best = max(records, key=lambda entry: entry.calculated_score)
        return "" if record is best else "자격증은 점수가 가장 높은 하나만 반영합니다."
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
