"""Ulsan 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal, ROUND_CEILING
from calc.scoring.utils import period_months_days
from .catalog import ITEM_BY_CODE
from .periods import assessment_year, event_notice, period_notice, period_score_in_windows
from .policy import ASSESSMENT_DATE
from .precision import ZERO, rounded

ISLAND_START = date(1967, 4, 1)
NEW_TRANSFER_START = date(2021, 3, 1)
HANSEN_END = date(2008, 12, 31)
HANSEN_RATES = ("0.021", "0.0007")

PERIOD_WINDOWS = {
    "ulsan_island_remote": {
        "grade_ga": [(ISLAND_START, ASSESSMENT_DATE, ("0.042", "0.0014"))],
        "grade_na": [(ISLAND_START, ASSESSMENT_DATE, ("0.034", "0.00113"))],
        "grade_da": [(ISLAND_START, ASSESSMENT_DATE, ("0.025", "0.00083"))],
        "grade_ra": [(ISLAND_START, ASSESSMENT_DATE, ("0.017", "0.00057"))],
        "soho_new": [(NEW_TRANSFER_START, ASSESSMENT_DATE, ("0.019", "0.00063"))],
        "hansen_school": [(date(1967, 3, 1), HANSEN_END, HANSEN_RATES)],
        # 5쪽 총괄표는 1972.1.1., 26쪽 본문은 1972.3.1. 26쪽 본문을 따름
        "hansen_class": [(date(1972, 3, 1), HANSEN_END, HANSEN_RATES)],
        # 학교와 학급을 나누기 전에 저장한 기록
        "hansen": [(date(1967, 3, 1), HANSEN_END, HANSEN_RATES)],
    },
    "ulsan_special_condition": {
        "rural": [(date(1995, 3, 1), date(2006, 2, 28), ("0.015", "0.0005"))],
        "grade_ga": [(date(2006, 3, 1), ASSESSMENT_DATE, ("0.015", "0.0005"))],
        # 나급지는 2016.3.1.에 배점이 바뀜
        "grade_na": [
            (date(2006, 3, 1), date(2016, 2, 29), ("0.01", "0.00033")),
            (date(2016, 3, 1), ASSESSMENT_DATE, ("0.012", "0.0004")),
        ],
    },
    "ulsan_leadership": {
        "head": [(date.min, ASSESSMENT_DATE, ("0.021", "0.0007"))],
        "specialist": [(date.min, ASSESSMENT_DATE, ("0.021", "0.0007"))],
    },
    "ulsan_special_education": {
        "special_school": [(date(1969, 3, 1), date(2007, 2, 28), ("0.021", "0.0007"))],
        "special_class": [(date(1973, 1, 1), date(2007, 2, 28), ("0.0105", "0.00035"))],
        "integrated_class": [(date(2002, 3, 1), date(2020, 2, 29), ("0.0053", "0.00018"))],
    },
    "ulsan_dispatch": {"default": [
        (date(2002, 1, 1), date(2020, 2, 29), ("0.021", "0.0007")),
        (date(2020, 3, 1), ASSESSMENT_DATE, ("0.01", "0.00033")),
    ]},
    "ulsan_itinerant": {"default": [
        (date(2002, 1, 1), date(2016, 2, 29), ("0.01", "0.00033")),
        (date(2016, 3, 1), ASSESSMENT_DATE, ("0.005", "0.00017")),
    ]},
    "ulsan_designated_school": {"default": [(date(1973, 1, 1), ASSESSMENT_DATE, ("0.01", "0.00033"))]},
    "ulsan_youth": {"default": [
        (date(2010, 3, 1), date(2016, 2, 29), ("0.002", "0.00007")),
        (date(2016, 3, 1), date(2021, 2, 28), ("0.003", "0.0001")),
    ]},
    "ulsan_student_club": {"default": [(date(2016, 3, 1), date(2021, 2, 28), ("0.003", "0.0001"))]},
}

# 보직교사·교육전문직원: 합하여 1.75점까지, 그 뒤 2020.3.1. 이후 보직교사 기간은 초과 경력
LEADERSHIP_MONTH_RATE = Decimal("0.021")
LEADERSHIP_DAY_RATE = Decimal("0.0007")
LEADERSHIP_BASE_CAP = Decimal("1.75")
LEADERSHIP_EXCESS_START = date(2020, 3, 1)
LEADERSHIP_EXCESS_RATE = (Decimal("0.0053"), Decimal("0.00018"))
LEADERSHIP_EXCESS_CAP = Decimal("0.4")

CERTIFICATE_SCORES = {"level_1": Decimal("0.5"), "level_2": Decimal("0.25")}

CONTEST_START = date(2010, 3, 1)
CONTEST_GRADES_END = date(2016, 2, 29)
CONTEST_END = date(2019, 2, 28)
CONTEST_SCORES = {"grade_1": Decimal("0.1"), "grade_2": Decimal("0.075"), "grade_3": Decimal("0.05")}
CONTEST_FLAT_SCORE = Decimal("0.05")


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    return PERIOD_WINDOWS[record.item_code].get(_variant(record), [])


def _recognized_time(records, start, end):
    """Add up the months and days of every period inside the given dates."""
    months = days = 0
    for record in records:
        if not record.start_date or not record.end_date:
            continue
        period_start, period_end = max(record.start_date, start), min(record.end_date, end)
        if period_start <= period_end:
            period_months, period_days = period_months_days(period_start, period_end)
            months += period_months
            days += period_days
    return months + days // 30, days % 30


def _leadership_base(time):
    return time[0] * LEADERSHIP_MONTH_RATE + time[1] * LEADERSHIP_DAY_RATE


def leadership_score(records):
    """Fill the basic points first, then score the head-teacher time left from 2020.3.1."""
    head = [record for record in records if _variant(record) == "head"]
    specialist = [record for record in records if _variant(record) == "specialist"]
    base = _leadership_base(_recognized_time(specialist, date.min, ASSESSMENT_DATE))
    base += _leadership_base(_recognized_time(head, date.min, date(2020, 2, 29)))
    base = min(base, LEADERSHIP_BASE_CAP)
    months, days = _recognized_time(head, LEADERSHIP_EXCESS_START, ASSESSMENT_DATE)
    needed = LEADERSHIP_BASE_CAP - base
    if _leadership_base((months, days)) <= needed:
        return base + _leadership_base((months, days))
    # 1.75점을 채우는 데 쓴 개월과 날을 빼고 남은 기간이 초과 경력
    used_months = int(needed // LEADERSHIP_MONTH_RATE)
    used_days = int(((needed - used_months * LEADERSHIP_MONTH_RATE) / LEADERSHIP_DAY_RATE).to_integral_value(
        rounding=ROUND_CEILING))
    left = max(months * 30 + days - used_months * 30 - used_days, 0)
    month_rate, day_rate = LEADERSHIP_EXCESS_RATE
    return LEADERSHIP_BASE_CAP + min(left // 30 * month_rate + left % 30 * day_rate, LEADERSHIP_EXCESS_CAP)


def contest_score(record):
    if not record.event_date or not CONTEST_START <= record.event_date <= CONTEST_END:
        return ZERO
    if _variant(record) not in CONTEST_SCORES:
        return ZERO
    return CONTEST_SCORES[_variant(record)] if record.event_date <= CONTEST_GRADES_END else CONTEST_FLAT_SCORE


def new_transfer_island_score(records):
    """도서·벽지 가운데 특수여건학교와 합산하는 2021.3.1. 이후 전입분."""
    return sum((record.calculated_score for record in records if _variant(record) == "soho_new"), ZERO)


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


def calculate_record_score(record):
    code = record.item_code
    if code == "ulsan_leadership":
        return rounded(leadership_score([record]))
    if code == "ulsan_certificate":
        return rounded(CERTIFICATE_SCORES.get(_variant(record), ZERO))
    if code == "ulsan_teaching_contest":
        return rounded(contest_score(record))
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code == "ulsan_leadership":
        score = leadership_score(records)
    elif item_code == "ulsan_certificate":
        score = max((record.calculated_score for record in records), default=ZERO)
    else:
        if item_code == "ulsan_teaching_contest":
            records = best_award_of_each_year(records)
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    code = record.item_code
    if code == "ulsan_certificate":
        best = max(records, key=lambda entry: entry.calculated_score)
        return "" if record is best else "자격증은 점수가 가장 높은 하나만 반영합니다."
    if code == "ulsan_teaching_contest":
        if not contest_score(record):
            return event_notice(record) or "2010.3.1.~2019.2.28.의 입상실적만 인정하므로 점수에 반영하지 않습니다."
        if not any(record is selected for selected in best_award_of_each_year(records)):
            return "같은 학년도의 입상실적은 점수가 가장 높은 1건만 반영합니다."
        return ""
    windows = _windows(record)
    if not windows:
        return "구분을 확인할 수 없어 점수에 반영하지 않습니다. 수정에서 구분을 다시 선택해주세요."
    message = period_notice(record, windows[0][0], windows[-1][1])
    if code == "ulsan_island_remote" and _variant(record) == "hansen":
        split = "학교와 학급의 인정 시작일이 달라 구분을 나누었습니다. 수정에서 학교와 학급 중 해당하는 구분을 다시 선택해주세요."
        return f"{split} {message}".strip()
    return message


def validate_input(item, cleaned):
    code = item["code"]
    if code == "ulsan_teaching_contest" and cleaned.get("event_date"):
        if not CONTEST_START <= cleaned["event_date"] <= CONTEST_END:
            return [("event_date", "2010.3.1.부터 2019.2.28.까지의 입상실적만 인정됩니다.")]
    if code in PERIOD_WINDOWS and cleaned.get("start_date") and cleaned.get("end_date"):
        windows = PERIOD_WINDOWS[code].get(cleaned.get("variant") or "default")
        if windows and (cleaned["end_date"] < windows[0][0] or cleaned["start_date"] > windows[-1][1]):
            return [("start_date", "인정 기간 밖입니다. 화면의 배점표와 안내에서 인정 기간을 확인해주세요.")]
    return []
