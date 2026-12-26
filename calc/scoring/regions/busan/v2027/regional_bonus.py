"""Busan 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal
from calc.scoring.utils import clamp
from . import common_bonus
from .catalog import ITEM_BY_CODE
from .periods import period_notice, period_score_in_windows, record_year
from .policy import ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, RESEARCH_SCHOOL_COMBINED_CAP
from .precision import ZERO, rounded


def _since(start, month_rate, day_rate):
    return [(start, ASSESSMENT_DATE, (month_rate, day_rate))]


def _until(end, month_rate, day_rate, start=date.min):
    return [(start, end, (month_rate, day_rate))]


PERIOD_WINDOWS = {
    "busan_island_remote": {
        "grade_ga": [
            (date(1967, 4, 1), date(1997, 12, 31), ("0.063", "0.0021")),
            (date(1998, 1, 1), date(2001, 12, 31), ("0.042", "0.0014")),
            (date(2002, 1, 1), date(2004, 2, 29), ("0.042", "0.0014")),
            (date(2004, 3, 1), date(2015, 2, 28), ("0.032", "0.0010")),
        ],
        "grade_na": [
            (date(1967, 4, 1), date(1997, 12, 31), ("0.051", "0.0017")),
            (date(1998, 1, 1), date(2001, 12, 31), ("0.034", "0.0011")),
            (date(2002, 1, 1), date(2004, 2, 29), ("0.034", "0.0011")),
            (date(2004, 3, 1), date(2015, 2, 28), ("0.027", "0.0009")),
        ],
        "grade_da": [
            (date(1967, 4, 1), date(1997, 12, 31), ("0.038", "0.0012")),
            (date(1998, 1, 1), date(2001, 12, 31), ("0.025", "0.0008")),
            (date(2002, 1, 1), date(2004, 2, 29), ("0.030", "0.0010")),
            (date(2004, 3, 1), date(2015, 2, 28), ("0.022", "0.0007")),
        ],
        "grade_ra": [
            (date(1967, 4, 1), date(1997, 12, 31), ("0.025", "0.0008")),
            (date(1998, 1, 1), date(2001, 12, 31), ("0.017", "0.0005")),
            (date(2002, 1, 1), date(2004, 2, 29), ("0.022", "0.0007")),
            (date(2004, 3, 1), date(2015, 2, 28), ("0.017", "0.0005")),
        ],
    },
    "busan_rural": {
        "gijang": _until(date(2004, 2, 29), "0.015", "0.0005", date(1996, 3, 1)) + _since(date(2004, 3, 1), "0.01", "0.0003"),
        "gangseo": _until(date(2004, 2, 29), "0.015", "0.0005", date(2002, 1, 1)) + _since(date(2004, 3, 1), "0.01", "0.0003"),
        "cheonga_before_2015": _since(date(2015, 3, 1), "0.017", "0.0005"),
        "cheonga_since_2015": _until(date(2016, 2, 29), "0.01", "0.0003", date(2015, 3, 1)) + _since(date(2016, 3, 1), "0.017", "0.0005"),
        "raised_rate": _since(date(2019, 3, 1), "0.012", "0.0004"),
        "improvement": _since(date(2007, 3, 1), "0.01", "0.0003"),
    },
    "busan_head": {
        "head": _since(date.min, "0.021", "0.0007"),
        "dispatch": _since(date(2002, 1, 1), "0.021", "0.0007"),
        "itinerant": _since(date(2016, 3, 1), "0.021", "0.0007"),
    },
    "busan_specialist": {"default": _since(date.min, "0.021", "0.0007")},
    "busan_special_education": {
        "special_school": _until(date(2005, 2, 28), "0.021", "0.0007"),
        "special_class_before_1995": _until(date(1995, 2, 28), "0.021", "0.0007", date(1985, 3, 1)),
        "special_class": _until(date(2005, 2, 28), "0.0105", "0.0003", date(1994, 9, 22)),
        "integrated_class": _until(date(2004, 2, 29), "0.0053", "0.0001", date(2002, 1, 1)),
        "hansen_school": _until(date(2006, 2, 28), "0.021", "0.0007"),
    },
    "busan_designated_school": {
        "research": _since(date.min, "0.01", "0.0003"),
        "invention": _until(date(2008, 12, 31), "0.0105", "0.0003", date(2002, 1, 1)) + _since(date(2009, 1, 1), "0.01", "0.0003"),
        "gifted": _since(date.min, "0.01", "0.0003"),
        "training_partner": _since(date.min, "0.01", "0.0003"),
        "english_center": _since(date.min, "0.01", "0.0003"),
        "new_school": _since(date(2023, 3, 1), "0.01", "0.0003"),
        "youth": _until(date(2024, 2, 29), "0.004", "0.0001"),
        "korean_class": _since(date(2016, 3, 1), "0.01", "0.0003"),
        "safety_school": _since(date(2024, 3, 1), "0.01", "0.0003"),
        "alternative_school": _since(date(2025, 3, 1), "0.01", "0.0003"),
    },
    "busan_excellent_teacher": {
        "default": _until(date(2016, 2, 29), "0.005", "0.00016", date(2013, 9, 1)) + _since(date(2016, 3, 1), "0.007", "0.0002"),
    },
    "busan_roster_teacher": {
        "first_year": _since(date(2018, 3, 1), "0.014", "0.0004"),
        "second_year": _since(date(2018, 3, 1), "0.028", "0.0009"),
    },
    "busan_balanced_school": {
        "west_north": _since(date(2024, 3, 1), "0.0033", "0.00011"),
        "south": _since(date(2024, 3, 1), "0.0017", "0.00005"),
    },
}

# 평정 규정 별표 5의 시기별 상한: (마지막 날, 도서·벽지, 농어촌, 농어촌+우수교사, 세 항목 소계, 특수교육까지 합계)
LOCATION_STAGES = (
    (date(2004, 2, 29), Decimal("2"), Decimal("1.5"), Decimal("1.5"), Decimal("3.5"), Decimal("4.75")),
    (date(2011, 2, 28), Decimal("1"), Decimal("0.75"), Decimal("0.75"), Decimal("1.75"), Decimal("3")),
    (date(2013, 8, 31), Decimal("1"), Decimal("0.75"), Decimal("0.75"), Decimal("1"), Decimal("2.25")),
    (date(2016, 2, 29), Decimal("1"), Decimal("0.75"), Decimal("1"), Decimal("1"), Decimal("2.25")),
)
LOCATION_ITEMS = ("busan_island_remote", "busan_rural", "busan_excellent_teacher", "busan_special_education")

HEAD_FORMER_END = date(1997, 12, 31)
HEAD_FORMER_CAP = Decimal("1.25")
ITINERANT_CAP = Decimal("0.75")

# 연구학교에 포함하는 경력: 번호별 (구분, 상한). 위에서부터 채움
RESEARCH_GROUPS = {
    "7": (("research",), Decimal("1.5")),
    "8": (("invention",), Decimal("0.75")),
    "9": (("gifted", "training_partner", "english_center", "new_school"), Decimal("0.5")),
    "11": (("youth",), Decimal("0.5")),
    "17": (("korean_class", "safety_school"), Decimal("0.5")),
    "20": (("alternative_school",), Decimal("0.5")),
}
RESEARCH_FORMER_END = date(2009, 2, 28)
RESEARCH_FORMER_CAP = Decimal("1.25")
PRACTICE_FIRST_YEAR = 2004
PRACTICE_WEEK_SCORE = Decimal("0.02")
PRACTICE_YEAR_CAP = Decimal("0.12")
PRACTICE_FORMER_LAST_YEAR = 2023
PRACTICE_FORMER_CAP = Decimal("0.25")
CERTIFICATE_SCORES = {"high": Decimal("0.5"), "low": Decimal("0.25")}


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    return PERIOD_WINDOWS[record.item_code].get(_variant(record), [])


def _next_day(day):
    return date.fromordinal(day.toordinal() + 1)


def _score_between(records, start, end):
    score = ZERO
    for record in records:
        windows = [(max(first, start), min(last, end), rates) for first, last, rates in _windows(record)]
        score += period_score_in_windows(record, [window for window in windows if window[0] <= window[1]])
    return score


def _location_stages(island, special):
    """별표 5 uses different totals after 2016.3.1. depending on earlier careers."""
    subtotal = Decimal("1") if island else Decimal("0.75")
    total = Decimal("1") if island or special else Decimal("0.75")
    return (*LOCATION_STAGES, (ASSESSMENT_DATE, Decimal("1"), Decimal("0.75"), Decimal("0.75"), subtotal, total))


def location_scores(record_map):
    """Add each stage up to its own limits. Points already earned earlier are never taken away."""
    records = {code: list(record_map.get(code, [])) for code in LOCATION_ITEMS}
    island, rural, award, special = LOCATION_ITEMS
    held = dict.fromkeys(LOCATION_ITEMS, ZERO)
    has_career = {code: any(record.calculated_score for record in records[code]) for code in (island, special)}
    start = date.min
    for end, island_cap, rural_cap, rural_award_cap, subtotal, total in _location_stages(has_career[island], has_career[special]):
        for code in LOCATION_ITEMS:
            rooms = [total - sum(held.values(), ZERO)]
            if code == special:
                rooms.append(ITEM_BY_CODE[special]["max_score"] - held[special])
            else:
                rooms.append(subtotal - held[island] - held[rural] - held[award])
            if code == island:
                rooms.append(island_cap - held[island])
            elif code == rural:
                rooms += [rural_cap - held[rural], rural_award_cap - held[rural] - held[award]]
            elif code == award:
                rooms += [ITEM_BY_CODE[award]["max_score"] - held[award], rural_award_cap - held[rural] - held[award]]
            held[code] += max(ZERO, min(_score_between(records[code], start, end), *rooms))
        start = _next_day(end)
    return {code: rounded(score) for code, score in held.items()}


def practice_score(records, first=PRACTICE_FIRST_YEAR, last=ASSESSMENT_SCHOOL_YEAR):
    """교육실습 지도 is limited for each school year."""
    weeks = {}
    for record in records:
        year = record_year(record)
        if first <= year <= last:
            weeks[year] = weeks.get(year, ZERO) + max(ZERO, clamp((record.input_data or {}).get("value")))
    return sum((min(count * PRACTICE_WEEK_SCORE, PRACTICE_YEAR_CAP) for count in weeks.values()), ZERO)


def capped_practice_score(records):
    former = min(practice_score(records, last=PRACTICE_FORMER_LAST_YEAR), PRACTICE_FORMER_CAP)
    return min(former + practice_score(records, first=PRACTICE_FORMER_LAST_YEAR + 1), ITEM_BY_CODE["busan_teaching_practice"]["max_score"])


def research_school_scores(record_map):
    """Combine 연구학교, 7~11, 17 and 20, with the lower limit for careers to 2009.2.28."""
    common = list(record_map.get("common_research_school", []))
    local = list(record_map.get("busan_designated_school", []))
    practice = list(record_map.get("busan_teaching_practice", []))
    rates = common_bonus.PERIOD_WINDOWS["common_research_school"][2]
    common_cap = ITEM_BY_CODE["common_research_school"]["max_score"]
    held = {"common": ZERO, **dict.fromkeys(RESEARCH_GROUPS, ZERO), "practice": ZERO}
    former_practice = practice_score(practice, last=RESEARCH_FORMER_END.year - 1)

    def add(key, score, cap, total):
        held[key] += max(ZERO, min(score, cap - held[key], total - sum(held.values(), ZERO)))

    for start, end, total, practice_total in (
        (date.min, RESEARCH_FORMER_END, RESEARCH_FORMER_CAP, min(former_practice, PRACTICE_FORMER_CAP)),
        (_next_day(RESEARCH_FORMER_END), ASSESSMENT_DATE, RESEARCH_SCHOOL_COMBINED_CAP, capped_practice_score(practice)),
    ):
        add("common", sum((period_score_in_windows(record, [(start, end, rates)]) for record in common), ZERO), common_cap, total)
        for key, (variants, cap) in RESEARCH_GROUPS.items():
            add(key, _score_between([record for record in local if _variant(record) in variants], start, end), cap, total)
        earlier = ZERO if start == date.min else min(former_practice, PRACTICE_FORMER_CAP)
        add("practice", practice_total - earlier, practice_total, total)
    return {
        "busan_designated_school": rounded(sum((held[key] for key in RESEARCH_GROUPS), ZERO)),
        "busan_teaching_practice": rounded(held["practice"]),
    }


def combined_scores(record_map):
    return {**location_scores(record_map), **research_school_scores(record_map)}


def head_score(records):
    itinerant = [record for record in records if _variant(record) == "itinerant"]
    others = [record for record in records if _variant(record) != "itinerant"]
    former = min(_score_between(others, date.min, HEAD_FORMER_END), HEAD_FORMER_CAP)
    return (former + _score_between(others, _next_day(HEAD_FORMER_END), ASSESSMENT_DATE)
            + min(_score_between(itinerant, date.min, ASSESSMENT_DATE), ITINERANT_CAP))


def calculate_record_score(record):
    if record.item_code == "busan_certificate":
        return rounded(CERTIFICATE_SCORES.get(_variant(record), ZERO))
    if record.item_code == "busan_teaching_practice":
        return rounded(practice_score([record]))
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code in LOCATION_ITEMS:
        return location_scores({item_code: records})[item_code]
    if item_code in ("busan_designated_school", "busan_teaching_practice"):
        return research_school_scores({item_code: records})[item_code]
    if item_code == "busan_head":
        score = head_score(records)
    elif item_code == "busan_certificate":
        score = max((record.calculated_score for record in records), default=ZERO)
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    if record.item_code == "busan_certificate":
        best = max(records, key=lambda entry: entry.calculated_score)
        return "" if record is best else "자격증은 점수가 가장 높은 하나만 반영합니다."
    if record.item_code == "busan_teaching_practice":
        return "" if record.calculated_score else f"{PRACTICE_FIRST_YEAR}~{ASSESSMENT_SCHOOL_YEAR}학년도의 실적만 인정하므로 점수에 반영하지 않습니다."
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
