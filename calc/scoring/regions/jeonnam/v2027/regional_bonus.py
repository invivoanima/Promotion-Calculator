"""Jeonnam 2027 regional bonus rules."""

from datetime import date
from decimal import Decimal
from calc.scoring.utils import decimal_value
from .periods import (
    ASSESSMENT_DATE, assessed_period_score, event_notice, period_notice, period_score_in_windows,
)
from .precision import ZERO, rounded
from .catalog import ITEM_BY_CODE


PERIOD_RATES = {'jeonnam_island_remote': {'island_ga': ('0.167', '0.0056'),
                           'island_na': ('0.125', '0.0042'),
                           'island_da': ('0.084', '0.0028'),
                           'island_ra': ('0.063', '0.0021'),
                           'remote_ga': ('0.084', '0.0028'),
                           'remote_na': ('0.063', '0.0021'),
                           'remote_da': ('0.050', '0.0017'),
                           'remote_ra': ('0.042', '0.0014')},
 'jeonnam_rural': {'rural_1': ('0.012', '0.0004'),
                   'rural_old': ('0.0119', '0.0004'),
                   'rural_2': ('0.008', '0.00027'),
                   'rural_3': ('0.006', '0.0002'),
                   'rural_2026_1': ('0.0114', '0.00038'),
                   'rural_2026_2': ('0.0105', '0.00035'),
                   'rural_2026_3': ('0.0097', '0.00032'),
                   'rural_2026_4': ('0.0079', '0.00026'),
                   'rural_2026_5': ('0.0063', '0.00021'),
                   'rural_2026_6': ('0.0053', '0.00018'),
                   'city_2026_4': ('0.0079', '0.00026'),
                   'city_2026_5': ('0.0063', '0.00021'),
                   'city_2026_6': ('0.0053', '0.00018')},
 'jeonnam_leadership': {'leadership_base': ('0.012', '0.0004'),
                        'leadership_supplement': ('0.003', '0.0001')},
 'jeonnam_designated_research': {'superintendent': ('0.0167', '0.00056'),
                                 'district': ('0.0139', '0.00047')},
 'jeonnam_residence': {'solo': ('0.0016', '0.000053'), 'family': ('0.0025', '0.000083')}}

DIRECT_VARIANT_SCORES = {'jeonnam_professional_activity': {'class_award': '0.25',
                                   'it_certificate': '0.25',
                                   'competition_gold': '0.25',
                                   'competition_silver': '0.1875',
                                   'competition_bronze': '0.125',
                                   'competition_science_gold': '0.25',
                                   'competition_science_silver': '0.1875',
                                   'competition_science_bronze': '0.125',
                                   'certificate_1': '0.3',
                                   'certificate_2': '0.2',
                                   'certificate_3': '0.1'},
 'jeonnam_good_lesson': {'school': '0.06', 'regional': '0.08'}}

# First recognized dates of the period-based items.
PERIOD_STARTS = {
    "jeonnam_leadership": {"leadership_supplement": date(2016, 3, 1)},
    "jeonnam_designated_research": {"superintendent": date(1973, 1, 1), "district": date(2002, 3, 1)},
    "jeonnam_residence": {"solo": date(2012, 6, 1), "family": date(2012, 6, 1)},
}
GOOD_LESSON_START = date(2012, 6, 1)
RURAL_OLD_START = date(1995, 1, 1)
RURAL_OLD_END = date(2013, 2, 28)
RURAL_THREE_GRADE_START = date(2013, 3, 1)
RURAL_THREE_GRADE_END = date(2026, 2, 28)
RURAL_SIX_GRADE_START = date(2026, 3, 1)
RURAL_THREE_GRADE_VARIANTS = {"rural_1", "rural_2", "rural_3"}
RURAL_SIX_GRADE_VARIANTS = {f"rural_2026_{grade}" for grade in range(1, 7)}
CITY_VARIANTS = {f"city_2026_{grade}" for grade in range(4, 7)}
CITY_MAX = Decimal("1.0")
# The manual raises this to 1.5 only for assessments after 2028-02-29.
RURAL_COMBINED_MAX = Decimal("1.0")
PROFESSIONAL_VARIANT_GROUP = {
    "regular": "legacy_regular",
    "ga": "ga", "da": "da", "ah": "ah",
    "na_subject": "na", "na_multigrade": "na", "na_vice_principal": "na", "na": "na",
    "ra_gifted": "ra", "ra_invention": "ra", "ra": "ra",
    "student_teacher": "ma", "youth": "ba",
    "class_award": "ja", "it_certificate": "cha",
    "competition_gold": "ta", "competition_silver": "ta", "competition_bronze": "ta",
    "competition_science_gold": "ta", "competition_science_silver": "ta", "competition_science_bronze": "ta",
    "hospital": "pa",
    "special_school": "ha", "special_class": "ha", "integrated_class": "ha",
    "certificate_1": "geo", "certificate_2": "geo", "certificate_3": "geo",
    "school_power": "deo", "good_lesson_extra": "reo", "leadership_extra": "meo",
}
PROFESSIONAL_GROUP_CAPS = {
    "ja": Decimal("0.25"), "cha": Decimal("0.25"),
    "geo": Decimal("0.3"), "deo": Decimal("0.2"), "meo": Decimal("0.25"),
}
PROFESSIONAL_DEFAULT_CAP = Decimal("0.5")
PROFESSIONAL_SINGLE_USE_VARIANTS = {"class_award", "it_certificate"}
PROFESSIONAL_COUNT_VARIANTS = {"school_power", "good_lesson_extra"}
_ACTIVITY_RATES = ("0.0105", "0.00035")
# Recognized periods and rates of item 6 (manual pages 40-41).
PROFESSIONAL_PERIOD_WINDOWS = {
    "ga": [(date(2002, 3, 1), date(2012, 5, 31), _ACTIVITY_RATES)],
    "na_subject": [(date(2009, 1, 1), date(2012, 2, 29), _ACTIVITY_RATES)],
    "na_multigrade": [(date(2009, 1, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "na_vice_principal": [(date(2012, 6, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "da": [(date(2009, 1, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "ra_gifted": [(date(2005, 3, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "ra_invention": [(date(2009, 1, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "ah": [(date(2009, 1, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    # Saved records that do not say which activity they are keep the widest period of their group.
    "na": [(date(2009, 1, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "ra": [(date(2005, 3, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "regular": [(date(2002, 3, 1), ASSESSMENT_DATE, _ACTIVITY_RATES)],
    "student_teacher": [(date(2005, 3, 1), ASSESSMENT_DATE, ("0.0315", "0.00105"))],
    "youth": [
        (date(2005, 3, 1), date(2012, 5, 31), _ACTIVITY_RATES),
        (date(2012, 6, 1), ASSESSMENT_DATE, ("0.0053", "0.000177")),
    ],
    "hospital": [(date.min, date(2008, 12, 31), ("0.0084", "0.00028"))],
    "special_school": [(date.min, date(2008, 2, 29), ("0.0084", "0.00028"))],
    "special_class": [(date.min, date(2008, 2, 29), ("0.0042", "0.00014"))],
    "integrated_class": [(date.min, date(2008, 2, 29), ("0.0021", "0.00007"))],
    "leadership_extra": [(date(2016, 3, 1), ASSESSMENT_DATE, ("0.003", "0.0001"))],
}
# First and last recognized achievement dates of item 6 (manual pages 40-41).
PROFESSIONAL_EVENT_PERIODS = {
    "class_award": (date(2009, 1, 1), date(2011, 12, 31)),
    "it_certificate": (date(1998, 1, 1), date(2013, 12, 31)),
    "competition_gold": (date(2005, 3, 1), ASSESSMENT_DATE),
    "competition_silver": (date(2005, 3, 1), ASSESSMENT_DATE),
    "competition_bronze": (date(2005, 3, 1), ASSESSMENT_DATE),
    "competition_science_gold": (date(2009, 1, 1), ASSESSMENT_DATE),
    "competition_science_silver": (date(2009, 1, 1), ASSESSMENT_DATE),
    "competition_science_bronze": (date(2009, 1, 1), ASSESSMENT_DATE),
    "school_power": (date(2014, 7, 1), ASSESSMENT_DATE),
}
PROFESSIONAL_RECLASSIFY_NOTICES = {
    "na": "나목은 활동마다 인정 기간이 달라 구분을 나누었습니다. 수정에서 구분을 다시 선택해주세요. 그전까지는 2009.1.1. 이후 기간을 모두 반영합니다.",
    "ra": "라목은 활동마다 인정 기간이 달라 구분을 나누었습니다. 수정에서 구분을 다시 선택해주세요. 그전까지는 2005.3.1. 이후 기간을 모두 반영합니다.",
}


def professional_group_scores(records):
    totals = {}
    for record in records:
        variant = (record.input_data or {}).get("variant", "")
        group = PROFESSIONAL_VARIANT_GROUP.get(variant, variant)
        totals[group] = totals.get(group, ZERO) + record.calculated_score
    return {
        group: min(score, PROFESSIONAL_GROUP_CAPS.get(group, PROFESSIONAL_DEFAULT_CAP))
        for group, score in totals.items()
    }


def is_dated_achievement(variant):
    return variant in DIRECT_VARIANT_SCORES["jeonnam_professional_activity"] or variant in PROFESSIONAL_COUNT_VARIANTS


def is_recognized_achievement(variant, day):
    """Undated saved records stay counted until the user enters the date."""
    if not day:
        return True
    start, end = PROFESSIONAL_EVENT_PERIODS.get(variant, (date.min, ASSESSMENT_DATE))
    return start <= day <= end


def _professional_activity_score(record):
    variant = record.input_data.get("variant", "")
    value = decimal_value(record.input_data.get("value"), "1")
    if is_dated_achievement(variant) and not is_recognized_achievement(variant, record.event_date):
        return ZERO
    if variant in DIRECT_VARIANT_SCORES["jeonnam_professional_activity"]:
        point = Decimal(DIRECT_VARIANT_SCORES["jeonnam_professional_activity"][variant])
        if variant.startswith("competition_"):
            point *= max(value, Decimal("1"))
        return point
    if variant == "good_lesson_extra":
        return Decimal("0.02") * value
    if variant == "school_power":
        return Decimal("0.036") * value
    return period_score_in_windows(record, PROFESSIONAL_PERIOD_WINDOWS.get(variant, []))


def rural_windows(variant):
    """Return the periods and rates one rural-school grade may use."""
    rates = PERIOD_RATES["jeonnam_rural"]
    old = (RURAL_OLD_START, RURAL_OLD_END, rates["rural_old"])
    if variant == "rural_old":
        return [old]
    if variant in RURAL_THREE_GRADE_VARIANTS:
        return [old, (RURAL_THREE_GRADE_START, RURAL_THREE_GRADE_END, rates[variant])]
    if variant in RURAL_SIX_GRADE_VARIANTS | CITY_VARIANTS:
        return [(RURAL_SIX_GRADE_START, ASSESSMENT_DATE, rates[variant])]
    return []


def rural_record_notice(record):
    """Point out saved records whose 2026-03-01 grade must be chosen by the user."""
    variant = (record.input_data or {}).get("variant", "")
    if variant == "rural_add":
        return (
            "추가경력 구분이 없어져 이 기록은 점수에 반영하지 않습니다. 수정에서 근무 당시 급지를 선택해주세요. "
            "같은 기간을 급지별 경력으로 이미 입력했다면 이 기록은 삭제해주세요."
        )
    if variant in RURAL_THREE_GRADE_VARIANTS and record.end_date and record.end_date > RURAL_THREE_GRADE_END:
        return (
            "2026.3.1. 이후 기간은 점수에 반영하지 않습니다. 이 기록의 종료일을 2026.2.28.로 고치고, "
            "이후 기간은 새 급지로 따로 추가해주세요."
        )
    return period_notice(record)


def professional_record_notice(record):
    variant = (record.input_data or {}).get("variant", "")
    if is_dated_achievement(variant):
        if variant in PROFESSIONAL_EVENT_PERIODS and not record.event_date:
            return "실적일이 없어 인정 기간을 확인하지 못했습니다. 수정에서 실적일을 입력해주세요."
        return event_notice(record, *PROFESSIONAL_EVENT_PERIODS.get(variant, ()))
    windows = PROFESSIONAL_PERIOD_WINDOWS.get(variant)
    if not windows:
        return period_notice(record)
    messages = [PROFESSIONAL_RECLASSIFY_NOTICES.get(variant, ""), period_notice(record, windows[0][0], windows[-1][1])]
    return " ".join(message for message in messages if message)


def record_notice(record):
    """Explain which saved dates are outside the recognized period."""
    code = record.item_code
    variant = (record.input_data or {}).get("variant", "")
    if code == "jeonnam_rural":
        return rural_record_notice(record)
    if code == "jeonnam_good_lesson":
        return event_notice(record, GOOD_LESSON_START)
    if code == "jeonnam_professional_activity":
        return professional_record_notice(record)
    return period_notice(record, PERIOD_STARTS.get(code, {}).get(variant))


def repeated_single_use_records(records):
    """Return class-award and IT-certificate records beyond the one allowed each."""
    seen, repeated = set(), []
    for record in records:
        variant = (record.input_data or {}).get("variant", "")
        if variant not in PROFESSIONAL_SINGLE_USE_VARIANTS or not record.calculated_score:
            continue
        if variant in seen:
            repeated.append(record)
        seen.add(variant)
    return repeated


def validate_input(item, cleaned):
    if item["code"] == "jeonnam_professional_activity":
        if cleaned.get("variant") in PROFESSIONAL_EVENT_PERIODS and not cleaned.get("event_date"):
            return [("event_date", "인정 기간을 확인할 수 있도록 실적일을 입력해주세요.")]
        return []
    if item["code"] != "jeonnam_rural":
        return []
    variant = cleaned.get("variant")
    start, end = cleaned.get("start_date"), cleaned.get("end_date")
    errors = []
    if variant in RURAL_THREE_GRADE_VARIANTS and end and end > RURAL_THREE_GRADE_END:
        errors.append(("end_date", "1~3급지는 2026.2.28.까지만 입력할 수 있습니다. 이후 기간은 새 급지로 따로 추가해주세요."))
    if variant in RURAL_SIX_GRADE_VARIANTS | CITY_VARIANTS and start and start < RURAL_SIX_GRADE_START:
        errors.append(("start_date", "새 급지는 2026.3.1. 이후 기간에만 적용합니다. 이전 기간은 당시 급지로 따로 추가해주세요."))
    return errors


def calculate_record_score(record):
    code = record.item_code
    data = record.input_data or {}
    variant = data.get("variant", "default")
    if code == "jeonnam_professional_activity":
        return rounded(_professional_activity_score(record))
    if code == "jeonnam_good_lesson":
        if record.event_date and not GOOD_LESSON_START <= record.event_date <= ASSESSMENT_DATE:
            return ZERO
        return rounded(Decimal(DIRECT_VARIANT_SCORES[code].get(variant, "0")) * max(decimal_value(data.get("value")), Decimal("1")))
    if code == "jeonnam_rural":
        return rounded(period_score_in_windows(record, rural_windows(variant)))
    rates = PERIOD_RATES.get(code, {}).get(variant)
    if not rates:
        return ZERO
    start = PERIOD_STARTS.get(code, {}).get(variant, date.min)
    return rounded(assessed_period_score(record, rates, start))


def calculate_item_score(item_code, records):
    if item_code == "jeonnam_rural":
        rural = sum((r.calculated_score for r in records if r.input_data.get("variant") not in CITY_VARIANTS), ZERO)
        city = sum((r.calculated_score for r in records if r.input_data.get("variant") in CITY_VARIANTS), ZERO)
        return rounded(min(rural + min(city, CITY_MAX), RURAL_COMBINED_MAX))
    if item_code == "jeonnam_leadership":
        base = sum((r.calculated_score for r in records if r.input_data.get("variant") == "leadership_base"), ZERO)
        supplement = sum((r.calculated_score for r in records if r.input_data.get("variant") == "leadership_supplement"), ZERO)
        return rounded(min(base, Decimal("1")) + min(supplement, Decimal("0.25")))
    if item_code == "jeonnam_professional_activity":
        total = sum(professional_group_scores(records).values(), ZERO)
        return rounded(min(total, ITEM_BY_CODE[item_code]["max_score"]))
    return rounded(min(sum((record.calculated_score for record in records), ZERO), ITEM_BY_CODE[item_code]["max_score"]))
