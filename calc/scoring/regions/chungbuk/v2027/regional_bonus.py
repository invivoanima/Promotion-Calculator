"""Chungbuk 2027 regional bonus rules (선택가산점, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal, ROUND_CEILING
from calc.scoring.utils import period_months_days
from .catalog import ITEM_BY_CODE
from .periods import assessment_year, event_notice, period_notice, period_score_in_windows, record_year
from .policy import ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR
from .precision import ZERO, rounded


def _always(month_rate, day_rate):
    return [(date.min, ASSESSMENT_DATE, (month_rate, day_rate))]


PERIOD_WINDOWS = {
    "chungbuk_designated_school": {"default": _always("0.01", "0.00033")},
    "chungbuk_leadership": {"default": _always("0.015", "0.0005")},
    "chungbuk_island_remote": {
        "grade_ga": _always("0.04", "0.0013"), "grade_na": _always("0.033", "0.0011"),
        "grade_da": _always("0.027", "0.0009"), "grade_ra": _always("0.02", "0.0006"),
        # 다른 시·도에서 취득한 경력은 충북 평정점의 50%
        "other_ga": _always("0.02", "0.00065"), "other_na": _always("0.0165", "0.00055"),
        "other_da": _always("0.0135", "0.00045"), "other_ra": _always("0.01", "0.0003"),
    },
    "chungbuk_rural": {
        "grade_ga": [(date(1995, 3, 1), ASSESSMENT_DATE, ("0.012", "0.0004"))],
        "grade_na": [(date(1995, 3, 1), ASSESSMENT_DATE, ("0.008", "0.00026"))],
        "grade_da": [(date(1995, 3, 1), ASSESSMENT_DATE, ("0.004", "0.00013"))],
    },
    "chungbuk_community_school": {
        "jecheon": [(date(2005, 1, 1), ASSESSMENT_DATE, ("0.0053", "0.00017"))],
        "cheongju_chungju": [(date(2021, 3, 1), ASSESSMENT_DATE, ("0.004", "0.00013"))],
    },
    "chungbuk_hansen_school": {"default": [(date.min, date(2008, 12, 31), ("0.015", "0.0005"))]},
    "chungbuk_special_education": {
        "special_school": [(date.min, date(2007, 12, 31), ("0.015", "0.0005"))],
        "special_class": [(date.min, date(2007, 12, 31), ("0.0075", "0.00025"))],
    },
    "chungbuk_duty": {
        "office": _always("0.015", "0.0005"), "science": _always("0.015", "0.0005"),
        "academic_planning": _always("0.0075", "0.00025"),
        "term_basic": _always("0.02", "0.0006"), "term_extended": _always("0.027", "0.0009"),
        "new_school": _always("0.004", "0.00013"), "considerate_school": _always("0.0027", "0.00009"),
        "acting_vice_principal": [(date(2022, 3, 1), ASSESSMENT_DATE, ("0.015", "0.0005"))],
    },
    "chungbuk_youth": {"default": [(date.min, date(2020, 2, 29), ("0.0027", "0.00009"))]},
}

# 보직교사·교육전문직원: 1.25점까지, 그 뒤 2022.3.1. 이후 기간은 초과 경력
LEADERSHIP_MONTH_RATE = Decimal("0.015")
LEADERSHIP_DAY_RATE = Decimal("0.0005")
LEADERSHIP_BASE_CAP = Decimal("1.25")
LEADERSHIP_EXCESS_START = date(2022, 3, 1)
LEADERSHIP_EXCESS_RATE = (Decimal("0.01"), Decimal("0.00033"))
LEADERSHIP_EXCESS_CAP = Decimal("0.36")

# 전담 근무경력의 구분별 상한. 임기제 기본·연장경력은 상한을 함께 사용
DUTY_CAPS = [
    (("office",), Decimal("0.65")), (("science",), Decimal("0.65")), (("academic_planning",), Decimal("1")),
    (("term_basic", "term_extended"), Decimal("0.96")), (("new_school",), Decimal("0.14")),
    (("considerate_school",), Decimal("0.12")), (("acting_vice_principal",), Decimal("0.65")),
]

CERTIFICATE_SCORES = {"level_1": Decimal("0.5"), "level_2": Decimal("0.4"), "level_3": Decimal("0.3")}
TEACHER_IT_SCORE = Decimal("0.083")

TEXTBOOK_SCORE = Decimal("0.132")
TEXTBOOK_CAP = Decimal("0.264")
TEXTBOOK_FORMER_END = date(2010, 12, 31)
TEXTBOOK_FORMER_CAP = Decimal("0.4")
TEXTBOOK_END = date(2021, 2, 28)

MERIT_SCORE = Decimal("0.1")
MERIT_VARIANTS = ("achievement", "guidance", "talent")
MERIT_VARIANT_CAP = Decimal("0.5")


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


def leadership_scores(records):
    """Return (basic points, excess points); time before 2022.3.1. only fills the basic points."""
    base = min(_leadership_base(_recognized_time(records, date.min, date(2022, 2, 28))), LEADERSHIP_BASE_CAP)
    months, days = _recognized_time(records, LEADERSHIP_EXCESS_START, ASSESSMENT_DATE)
    needed = LEADERSHIP_BASE_CAP - base
    if _leadership_base((months, days)) <= needed:
        return base + _leadership_base((months, days)), ZERO
    # 1.25점을 채우는 데 쓴 개월과 날을 빼고 남은 기간이 초과 경력
    used_months = int(needed // LEADERSHIP_MONTH_RATE)
    used_days = int(((needed - used_months * LEADERSHIP_MONTH_RATE) / LEADERSHIP_DAY_RATE).to_integral_value(
        rounding=ROUND_CEILING))
    left = max(months * 30 + days - used_months * 30 - used_days, 0)
    month_rate, day_rate = LEADERSHIP_EXCESS_RATE
    return LEADERSHIP_BASE_CAP, min(left // 30 * month_rate + left % 30 * day_rate, LEADERSHIP_EXCESS_CAP)


def duty_score(records):
    return sum((min(sum((record.calculated_score for record in records if _variant(record) in variants), ZERO), cap)
                for variants, cap in DUTY_CAPS), ZERO)


def certificate_score(records):
    """The best certificate plus the separate 교원정보활용기능장 points."""
    best = max((CERTIFICATE_SCORES.get(_variant(record), ZERO) for record in records), default=ZERO)
    return best + (TEACHER_IT_SCORE if any(_variant(record) == "teacher_it" for record in records) else ZERO)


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


def textbook_score(records):
    """Keep up to 0.4 earned by 2010; later books only fill up to 0.264."""
    selected = best_award_of_each_year(records)
    former = min(sum((record.calculated_score for record in selected if record.event_date <= TEXTBOOK_FORMER_END), ZERO),
                 TEXTBOOK_FORMER_CAP)
    later = sum((record.calculated_score for record in selected if record.event_date > TEXTBOOK_FORMER_END), ZERO)
    return max(former, min(former + later, TEXTBOOK_CAP))


def selected_merit_records(records):
    """The same kind of merit is not recognized two years in a row."""
    selected, last_year = [], {}
    for record in sorted(records, key=record_year):
        variant, year = _variant(record), record_year(record)
        if record.calculated_score and year - last_year.get(variant, 0) >= 2:
            selected.append(record)
            last_year[variant] = year
    return selected


def merit_score(records):
    selected = selected_merit_records(records)
    return sum((min(sum((record.calculated_score for record in selected if _variant(record) == variant), ZERO),
                    MERIT_VARIANT_CAP) for variant in MERIT_VARIANTS), ZERO)


def calculate_record_score(record):
    code = record.item_code
    if code == "chungbuk_leadership":
        return rounded(sum(leadership_scores([record])))
    if code == "chungbuk_certificate":
        return rounded(certificate_score([record]))
    if code == "chungbuk_textbook":
        return TEXTBOOK_SCORE if record.event_date and record.event_date <= TEXTBOOK_END else ZERO
    if code == "chungbuk_merit":
        known = _variant(record) in MERIT_VARIANTS and 0 < record_year(record) <= ASSESSMENT_SCHOOL_YEAR
        return MERIT_SCORE if known else ZERO
    return rounded(period_score_in_windows(record, _windows(record)))


def calculate_item_score(item_code, records):
    if item_code == "chungbuk_leadership":
        score = sum(leadership_scores(records))
    elif item_code == "chungbuk_duty":
        score = duty_score(records)
    elif item_code == "chungbuk_certificate":
        score = certificate_score(records)
    elif item_code == "chungbuk_textbook":
        score = textbook_score(records)
    elif item_code == "chungbuk_merit":
        score = merit_score(records)
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    code = record.item_code
    if code == "chungbuk_certificate":
        same_kind = [entry for entry in records if (_variant(entry) == "teacher_it") == (_variant(record) == "teacher_it")]
        best = max(same_kind, key=lambda entry: entry.calculated_score)
        return "" if record is best else "자격증은 점수가 가장 높은 하나만 반영합니다."
    if code == "chungbuk_textbook":
        if not record.calculated_score:
            return event_notice(record) or "2021.2.28.까지 심의가 끝난 실적만 인정하므로 점수에 반영하지 않습니다."
        if not any(record is selected for selected in best_award_of_each_year(records)):
            return "같은 연도의 집필실적은 1종만 반영합니다."
        return ""
    if code == "chungbuk_merit":
        if not any(record is selected for selected in selected_merit_records(records)):
            return "같은 구분의 유공 실적은 2년 연속 인정하지 않으므로 점수에 반영하지 않습니다."
        return ""
    windows = _windows(record)
    if not windows:
        return "구분을 확인할 수 없어 점수에 반영하지 않습니다. 수정에서 구분을 다시 선택해주세요."
    return period_notice(record, windows[0][0], windows[-1][1])


def validate_input(item, cleaned):
    code = item["code"]
    if code == "chungbuk_textbook" and cleaned.get("event_date") and cleaned["event_date"] > TEXTBOOK_END:
        return [("event_date", "2021.2.28.까지 심의가 끝난 실적만 인정됩니다.")]
    if code in PERIOD_WINDOWS and cleaned.get("start_date") and cleaned.get("end_date"):
        windows = PERIOD_WINDOWS[code].get(cleaned.get("variant") or "default")
        if windows and (cleaned["end_date"] < windows[0][0] or cleaned["start_date"] > windows[-1][1]):
            return [("start_date", "인정 기간 밖입니다. 화면의 배점표와 안내에서 인정 기간을 확인해주세요.")]
    return []
