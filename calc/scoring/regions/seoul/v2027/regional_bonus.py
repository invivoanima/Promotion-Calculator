"""Seoul 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal, ROUND_CEILING
from calc.scoring.utils import period_months_days
from .catalog import ITEM_BY_CODE
from .periods import period_notice, period_score_in_windows
from .policy import ASSESSMENT_DATE
from .precision import ZERO, rounded

RESEARCH_RATES = ("0.01", "0.00033")
SPECIAL_RATES = ("0.021", "0.0007")
SPECIAL_CLASS_RATES = ("0.0105", "0.00035")
OLD_RULE_END = date(1997, 12, 31)
SPECIAL_EDUCATION_END = date(2005, 12, 31)
HANSEN_CAP = Decimal("1.25")

PERIOD_WINDOWS = {
    "seoul_leadership": {"default": [(date.min, ASSESSMENT_DATE, ("0.021", "0.0007"))]},
    "seoul_specialist": {"default": [(date.min, ASSESSMENT_DATE, ("0.021", "0.0007"))]},
    "seoul_island_remote": {
        "grade_ga": [(date.min, OLD_RULE_END, ("0.042", "0.0014"))],
        "grade_na": [(date.min, OLD_RULE_END, ("0.034", "0.00113"))],
        "grade_da": [(date.min, OLD_RULE_END, ("0.025", "0.00083"))],
        "grade_ra": [(date.min, OLD_RULE_END, ("0.017", "0.00057"))],
        "hansen": [(date.min, OLD_RULE_END, ("0.021", "0.0007"))],
    },
    "seoul_designated_school": {
        "research": [(date.min, ASSESSMENT_DATE, RESEARCH_RATES)],
        "good_school": [(date(2006, 7, 1), ASSESSMENT_DATE, RESEARCH_RATES)],
        "afterschool": [(date(2006, 7, 1), ASSESSMENT_DATE, RESEARCH_RATES)],
        "training_partner": [(date(2007, 3, 1), ASSESSMENT_DATE, RESEARCH_RATES)],
        "teacher_evaluation": [(date.min, ASSESSMENT_DATE, RESEARCH_RATES)],
        "improvement": [(date.min, ASSESSMENT_DATE, RESEARCH_RATES)],
        "practice": [
            (date.min, date(2004, 2, 29), ("0.021", "0.0007")),
            (date(2004, 3, 1), ASSESSMENT_DATE, RESEARCH_RATES),
        ],
    },
    "seoul_special_education": {
        "special_school": [(date.min, SPECIAL_EDUCATION_END, SPECIAL_RATES)],
        "special_class": [(date.min, SPECIAL_EDUCATION_END, SPECIAL_CLASS_RATES)],
        "returnee_class": [(date(2002, 3, 1), date(2010, 2, 28), SPECIAL_CLASS_RATES)],
    },
    "seoul_neulbom": {"default": [(date(2025, 3, 1), ASSESSMENT_DATE, ("0.005", "0.00017"))]},
    "seoul_youth_recent": {"default": [(date(2019, 1, 1), date(2022, 2, 28), ("0.006", "0.0002"))]},
    "seoul_youth_former": {"default": [
        (date(2007, 3, 1), date(2014, 2, 28), ("0.005", "0.00017")),
        (date(2014, 3, 1), date(2018, 12, 31), ("0.006", "0.0002")),
    ]},
}

# 1994.9.22. 전부터 맡은 특수학급은 1995.2.28.까지 종전 배점을 적용
SPECIAL_CLASS_RULE_CHANGE = date(1994, 9, 22)
EARLY_SPECIAL_CLASS_WINDOWS = [
    (date.min, date(1995, 2, 28), SPECIAL_RATES),
    (date(1995, 3, 1), SPECIAL_EDUCATION_END, SPECIAL_CLASS_RATES),
]

# 보직교사: 2점까지 기본 경력, 2점을 채운 뒤 2022.3.1. 이후 기간은 초과 경력
LEADERSHIP_MONTH_RATE = Decimal("0.021")
LEADERSHIP_DAY_RATE = Decimal("0.0007")
LEADERSHIP_BASE_CAP = Decimal("2")
LEADERSHIP_FORMER_END = date(2009, 2, 28)
LEADERSHIP_FORMER_CAP = Decimal("1.75")
LEADERSHIP_EXCESS_START = date(2022, 3, 1)
LEADERSHIP_EXCESS_RATE = (Decimal("0.01"), Decimal("0.00033"))
LEADERSHIP_EXCESS_CAP = Decimal("0.48")


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    variant = _variant(record)
    if variant == "special_class" and record.start_date and record.start_date < SPECIAL_CLASS_RULE_CHANGE:
        return EARLY_SPECIAL_CLASS_WINDOWS
    return PERIOD_WINDOWS[record.item_code].get(variant, [])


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
    """Fill the two basic points in date order, then score what is left from 2022.3.1."""
    records = list(records)
    former = _leadership_base(_recognized_time(records, date.min, LEADERSHIP_FORMER_END))
    middle = _leadership_base(_recognized_time(records, date(2009, 3, 1), date(2022, 2, 28)))
    months, days = _recognized_time(records, LEADERSHIP_EXCESS_START, ASSESSMENT_DATE)
    base = min(min(former, LEADERSHIP_FORMER_CAP) + middle, LEADERSHIP_BASE_CAP)
    needed = LEADERSHIP_BASE_CAP - base
    if _leadership_base((months, days)) <= needed:
        return base + _leadership_base((months, days))
    # 2점을 채우는 데 쓴 개월과 날을 빼고 남은 기간이 초과 경력
    used_months = int(needed // LEADERSHIP_MONTH_RATE)
    used_days = int(((needed - used_months * LEADERSHIP_MONTH_RATE) / LEADERSHIP_DAY_RATE).to_integral_value(
        rounding=ROUND_CEILING))
    left = max(months * 30 + days - used_months * 30 - used_days, 0)
    month_rate, day_rate = LEADERSHIP_EXCESS_RATE
    excess = left // 30 * month_rate + left % 30 * day_rate
    return LEADERSHIP_BASE_CAP + min(excess, LEADERSHIP_EXCESS_CAP)


def calculate_record_score(record):
    if record.item_code == "seoul_leadership":
        return rounded(leadership_score([record]))
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code == "seoul_leadership":
        score = leadership_score(records)
    elif item_code == "seoul_island_remote":
        hansen = sum((r.calculated_score for r in records if _variant(r) == "hansen"), ZERO)
        remote = sum((r.calculated_score for r in records if _variant(r) != "hansen"), ZERO)
        score = min(hansen, HANSEN_CAP) + remote
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    windows = _windows(record)
    if not windows:
        return "구분을 확인할 수 없어 점수에 반영하지 않습니다. 수정에서 구분을 다시 선택해주세요."
    return period_notice(record, windows[0][0], windows[-1][1])


def validate_input(item, cleaned):
    if cleaned.get("start_date") and cleaned.get("end_date"):
        windows = PERIOD_WINDOWS[item["code"]].get(cleaned.get("variant") or "default")
        if windows and (cleaned["end_date"] < windows[0][0] or cleaned["start_date"] > windows[-1][1]):
            return [("start_date", "인정 기간 밖입니다. 화면의 배점표와 안내에서 인정 기간을 확인해주세요.")]
    return []
