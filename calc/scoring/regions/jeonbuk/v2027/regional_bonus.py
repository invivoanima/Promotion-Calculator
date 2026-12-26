"""Jeonbuk 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal
from calc.scoring.utils import clamp
from .catalog import ITEM_BY_CODE
from .periods import assessment_year, event_notice, period_notice, period_score_in_windows, record_year
from .policy import ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR
from .precision import ZERO, rounded

HEAD_START = date(1971, 3, 1)
FORMER_END = date(1997, 12, 31)
ISLAND_START = date(1967, 4, 1)
SCHOOL_SIZE_START = date(2024, 3, 1)
RURAL_START = date(1995, 3, 1)
RURAL_CITY_START = date(2003, 1, 1)
RURAL_TOWN_RATES = ("0.015", "0.0005")
RURAL_CITY_RATES = ("0.013", "0.00043")

PERIOD_WINDOWS = {
    # 1997.12.31.까지의 경력에는 별도 상한이 있어 두 기간으로 나눔
    "jeonbuk_head": {"default": [
        (HEAD_START, FORMER_END, ("0.018", "0.0006")),
        (date(1998, 1, 1), ASSESSMENT_DATE, ("0.018", "0.0006")),
    ]},
    "jeonbuk_specialist": {"default": [
        (date.min, FORMER_END, ("0.021", "0.0007")),
        (date(1998, 1, 1), ASSESSMENT_DATE, ("0.021", "0.0007")),
    ]},
    "jeonbuk_island_remote": {
        "grade_ga": [(ISLAND_START, ASSESSMENT_DATE, ("0.053", "0.00176"))],
        "grade_na": [(ISLAND_START, ASSESSMENT_DATE, ("0.045", "0.0015"))],
        "grade_da": [(ISLAND_START, ASSESSMENT_DATE, ("0.036", "0.0012"))],
        "grade_ra": [(ISLAND_START, ASSESSMENT_DATE, ("0.023", "0.00076"))],
    },
    "jeonbuk_rural": {
        "town": [(RURAL_START, ASSESSMENT_DATE, RURAL_TOWN_RATES)],
        "city": [(RURAL_CITY_START, ASSESSMENT_DATE, RURAL_CITY_RATES)],
    },
    "jeonbuk_school_size": {
        "size_20": [(SCHOOL_SIZE_START, ASSESSMENT_DATE, ("0.009", "0.0003"))],
        "size_30": [(SCHOOL_SIZE_START, ASSESSMENT_DATE, ("0.01", "0.00033"))],
        "size_42": [(SCHOOL_SIZE_START, ASSESSMENT_DATE, ("0.011", "0.00036"))],
        "size_43": [(SCHOOL_SIZE_START, ASSESSMENT_DATE, ("0.012", "0.0004"))],
    },
    "jeonbuk_homeroom": {"default": [(date(2024, 3, 1), ASSESSMENT_DATE, ("0.002", "0.00006"))]},
    "jeonbuk_special_education": {
        "hansen": [(date.min, date(2011, 12, 31), ("0.021", "0.0007"))],
        "special_school": [(date.min, date(2008, 12, 31), ("0.021", "0.0007"))],
        "special_class": [
            (date.min, date(1995, 2, 28), ("0.021", "0.0007")),
            (date(1995, 3, 1), date(2008, 12, 31), ("0.0105", "0.00035")),
        ],
        "special_class_new": [(date(1994, 9, 22), date(2008, 12, 31), ("0.0105", "0.00035"))],
    },
    "jeonbuk_designated_school": {"default": [(date(1973, 1, 1), ASSESSMENT_DATE, ("0.008", "0.00026"))]},
}

# 1997.12.31.까지의 경력은 보직교사 5년, 장학사·교육연구사 3년까지만 인정
FORMER_CAPS = {"jeonbuk_head": Decimal("1.08"), "jeonbuk_specialist": Decimal("0.756")}

# 농어촌학교 상한은 취득 시기에 따라 2.3점, 2.5점, 1.25점으로 바뀜
RURAL_PERIODS = [
    (date.min, date(2014, 2, 28)), (date(2014, 3, 1), date(2026, 2, 28)), (date(2026, 3, 1), ASSESSMENT_DATE),
]
RURAL_CAP_BEFORE_2014 = Decimal("2.3")
RURAL_CAP_BEFORE_2026 = Decimal("2.5")
RURAL_CAP_SINCE_2026 = Decimal("1.25")

CERTIFICATE_SCORES = {"level_1": Decimal("0.3"), "level_2": Decimal("0.2"), "level_3": Decimal("0.1")}
# 1년 0.09점(월 0.01점 × 9개월)을 근무 월수 비율로 나눔
PRACTICE_YEAR_SCORE = Decimal("0.09")
PRACTICE_FIRST_YEAR = 2004
YOUTH_YEAR_SCORE = Decimal("0.025")
YOUTH_LAST_YEAR = 2017
SPORTS_START = date(2004, 1, 1)
SPORTS_SCORES = {"rank_1": Decimal("0.144"), "rank_2": Decimal("0.12"), "rank_3": Decimal("0.1")}


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    return PERIOD_WINDOWS[record.item_code].get(_variant(record), [])


def _score_between(record, start, end):
    windows = [(max(first, start), min(last, end), rates) for first, last, rates in _windows(record)]
    return period_score_in_windows(record, [window for window in windows if window[0] <= window[1]])


def former_capped_score(item_code, records):
    """Cap the periods up to 1997.12.31. before adding the later ones."""
    former = sum((_score_between(record, date.min, FORMER_END) for record in records), ZERO)
    later = sum((_score_between(record, date(1998, 1, 1), ASSESSMENT_DATE) for record in records), ZERO)
    return min(former, FORMER_CAPS[item_code]) + later


def rural_score(records):
    """Keep points earned under the former limits; later periods only fill up to 1.25."""
    before_2014, before_2026, since_2026 = (
        sum((_score_between(record, start, end) for record in records), ZERO) for start, end in RURAL_PERIODS)
    kept = min(min(before_2014, RURAL_CAP_BEFORE_2014) + before_2026, RURAL_CAP_BEFORE_2026)
    return max(kept, min(kept + since_2026, RURAL_CAP_SINCE_2026))


def practice_score(record):
    if not PRACTICE_FIRST_YEAR <= record_year(record) <= ASSESSMENT_SCHOOL_YEAR:
        return ZERO
    return PRACTICE_YEAR_SCORE * clamp((record.input_data or {}).get("value"), upper="12") / 12


def sports_score(record):
    if not record.event_date or not SPORTS_START <= record.event_date <= ASSESSMENT_DATE:
        return ZERO
    return SPORTS_SCORES.get(_variant(record), ZERO)


def best_award_of_each_year(records):
    """Keep only the highest award of each assessment year."""
    best = {}
    for record in records:
        if not record.calculated_score:
            continue
        year = assessment_year(record.event_date)
        if year not in best or record.calculated_score > best[year].calculated_score:
            best[year] = record
    return list(best.values())


def yearly_capped_score(records, yearly_cap):
    years = {}
    for record in records:
        year = record_year(record)
        years[year] = min(years.get(year, ZERO) + record.calculated_score, yearly_cap)
    return sum(years.values(), ZERO)


def calculate_record_score(record):
    code = record.item_code
    if code == "jeonbuk_certificate":
        return rounded(CERTIFICATE_SCORES.get(_variant(record), ZERO))
    if code == "jeonbuk_teaching_practice":
        return rounded(practice_score(record))
    if code == "jeonbuk_youth":
        return YOUTH_YEAR_SCORE if 0 < record_year(record) <= YOUTH_LAST_YEAR else ZERO
    if code == "jeonbuk_sports_guidance":
        return rounded(sports_score(record))
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code in FORMER_CAPS:
        score = former_capped_score(item_code, records)
    elif item_code == "jeonbuk_rural":
        score = rural_score(records)
    elif item_code == "jeonbuk_certificate":
        score = max((record.calculated_score for record in records), default=ZERO)
    elif item_code == "jeonbuk_teaching_practice":
        score = yearly_capped_score(records, PRACTICE_YEAR_SCORE)
    elif item_code == "jeonbuk_youth":
        score = yearly_capped_score(records, YOUTH_YEAR_SCORE)
    else:
        if item_code == "jeonbuk_sports_guidance":
            records = best_award_of_each_year(records)
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    code = record.item_code
    if code == "jeonbuk_certificate":
        best = max(records, key=lambda entry: entry.calculated_score)
        return "" if record is best else "자격증은 점수가 가장 높은 하나만 반영합니다."
    if code in ("jeonbuk_teaching_practice", "jeonbuk_youth"):
        return "" if record.calculated_score else "인정하는 연도가 아니어서 점수에 반영하지 않습니다."
    if code == "jeonbuk_sports_guidance":
        if not sports_score(record):
            return event_notice(record) or "2004.1.1. 이후의 실적만 인정하므로 점수에 반영하지 않습니다."
        if not any(record is selected for selected in best_award_of_each_year(records)):
            return "같은 학년도의 실적은 점수가 가장 높은 1건만 반영합니다."
        return ""
    windows = _windows(record)
    if not windows:
        return "구분을 확인할 수 없어 점수에 반영하지 않습니다. 수정에서 구분을 다시 선택해주세요."
    return period_notice(record, windows[0][0], windows[-1][1])


def validate_input(item, cleaned):
    code = item["code"]
    if code == "jeonbuk_sports_guidance" and cleaned.get("event_date"):
        if not SPORTS_START <= cleaned["event_date"] <= ASSESSMENT_DATE:
            return [("event_date", "2004.1.1.부터 평정 기준일(2027.2.28.)까지의 실적만 인정됩니다.")]
    if code in PERIOD_WINDOWS and cleaned.get("start_date") and cleaned.get("end_date"):
        windows = PERIOD_WINDOWS[code].get(cleaned.get("variant") or "default")
        if windows and (cleaned["end_date"] < windows[0][0] or cleaned["start_date"] > windows[-1][1]):
            return [("start_date", "인정 기간 밖입니다. 화면의 배점표와 안내에서 인정 기간을 확인해주세요.")]
    return []
