"""충청북도 2027 rule provider, checked against the 충청북도교육청 초등교육공무원 승진가산점 평정 규정(2026. 8. 20. 일부개정).

See docs/reviews/2027-chungbuk-rules.md for sources and unresolved rules.
"""
from decimal import Decimal
from .catalog import CATEGORIES, CATEGORY_BY_CODE, ITEMS, ITEM_BY_CODE
from . import career, work, training, common_bonus, regional_bonus
from .periods import period_notice
from .policy import (
    ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, DUTY_COMBINED_CAP, EDUCATION_COMBINED_CAP, RESEARCH_SCHOOL_COMBINED_CAP, SCHOOL_LOCATION_COMBINED_CAP,
)
from .precision import ZERO, rounded, rounded_training_total
from .work import selected_work_performance_records
from .training import converted_training_score, training_job_record_score, eligible_training_job_records, selected_training_job_records
from .common_bonus import common_training_credit_contributions

REGION_CODE = "chungbuk"
RULE_YEAR = CURRENT_RULE_YEAR
RULE_DATE = "2027. 2. 28."
ROSTER_DATE = "2027. 3. 31."
REGIONAL_BONUS_AVAILABLE = True
VERIFICATION_STATUS = "manual_audited"
RULE_NOTICE = ""
# 합산 상한과 적용하는 순서. 앞의 항목부터 채움
COMBINED_LIMITS = (
    (RESEARCH_SCHOOL_COMBINED_CAP, ("common_research_school", "chungbuk_designated_school")),
    (SCHOOL_LOCATION_COMBINED_CAP, ("chungbuk_island_remote", "chungbuk_rural", "chungbuk_community_school")),
    (EDUCATION_COMBINED_CAP, ("chungbuk_youth", "chungbuk_textbook", "chungbuk_merit")),
)
SUMMARY_ADJUSTED_ITEMS = {"chungbuk_duty", *(code for _, codes in COMBINED_LIMITS for code in codes[1:])}
# 2026년 화면의 교감 자격연수 성적은 1급 정교사 자격연수 성적으로 이어 쓰지 않는다.
GUEST_FALLBACK_EXCLUDED_ITEMS = ("training_qualification",)
SCORE_ITEM_TEMPLATE = "calc/new/region_score_item.html"
MANUAL_STATIC_PATH = ""
RESOURCE_NOTES = [
    {"badge": "근거 자료", "title": "충청북도교육청 초등교육공무원 승진가산점 평정 규정", "description": "2026.8.20. 개정된 가산점 평정 규정을 기준으로 공통가산점과 선택가산점을 계산합니다. 규정은 2027.3.1.부터 시행됩니다."},
    {"badge": "확인 필요", "title": "경력·근무성적·연수성적", "description": "충북의 가산점 규정에는 경력, 근무성적, 연수성적 계산식이 없습니다. 이 세 영역은 전국에 함께 적용되는 교육공무원 승진규정의 배점으로 계산하므로 세부 인정 기준은 충북교육청 안내를 확인해주세요."},
    {"badge": "변경", "title": "자격연수 성적", "description": "교감 자격연수 대상자 순위명부 기준으로 바꾸어 1급 정교사 자격연수 성적에 0.025 계수를 적용합니다. 이전에 입력한 교감 자격연수 성적은 점수에 넣지 않으므로 1급 정교사 성적을 입력해주세요."},
    {"badge": "변경", "title": "직무연수 학점 가산점", "description": "학점당 0.02점, 연도별 4학점(0.08점), 전체 1점까지 인정합니다. 이전 기본 계산의 연 0.12점 대신 충북 기준을 적용했습니다."},
    {"badge": "신규", "title": "선택가산점", "description": "연구학교, 보직교사·교육전문직원, 도서·벽지, 농촌교육진흥학교, 지역사회학교, 특수학교, 자격증, 전담 근무경력, 교육력 제고 실적을 입력하고 총점에 반영합니다. 최대 9.383점입니다."},
    {"badge": "통합 상한", "title": "함께 적용하는 상한", "description": "연구학교와 교육실습협력학교는 공통가산점까지 합하여 1.25점, 도서·벽지와 농촌교육진흥학교와 지역사회학교는 합하여 2점, 전담 근무경력은 보직교사 초과 경력까지 합하여 1.2점, 교육력 제고 실적은 합하여 1.5점까지 인정합니다."},
    {"badge": "자격요건", "title": "교감 자격연수 대상자", "description": "한국사능력검정 3급 이상 또는 임용 후 이수한 한국사 연수 60시간 이상이 필요하며 총점과 별도로 관리합니다."},
]
CATEGORY_MODULES = {"career": career, "work": work, "training": training,
                    "common_bonus": common_bonus, "regional_bonus": regional_bonus}


def calculate_record_score(record):
    item = ITEM_BY_CODE[record.item_code]
    return CATEGORY_MODULES[item["category"]].calculate_record_score(record)


def calculate_item_score_from_records(item_code, records):
    records = list(records)
    if not records:
        return ZERO
    return CATEGORY_MODULES[ITEM_BY_CODE[item_code]["category"]].calculate_item_score(item_code, records)


def validate_input(item, cleaned):
    errors = []
    for name, config in item.get("fields", {}).items():
        value = cleaned.get(name)
        if value is None or config.get("input_type") != "number":
            continue
        if "min" in config and value < Decimal(str(config["min"])):
            errors.append((name, f"{config['min']} 이상으로 입력해주세요."))
        if "max" in config and value > Decimal(str(config["max"])):
            errors.append((name, f"{config['max']} 이하로 입력해주세요."))
    if item["category"] == "training":
        errors.extend(training.validate_input(item, cleaned))
    elif item["category"] == "regional_bonus":
        errors.extend(regional_bonus.validate_input(item, cleaned))
    return errors


def finalize_summary(summary, record_map):
    """Apply the limits shared between items, then the category limits."""
    items = summary["items"]
    for cap, codes in COMBINED_LIMITS:
        remaining = cap
        for code in codes:
            items[code] = rounded(min(items[code], remaining))
            remaining -= items[code]
    _, leadership_excess = regional_bonus.leadership_scores(record_map.get("chungbuk_leadership", []))
    items["chungbuk_duty"] = rounded(min(items["chungbuk_duty"], DUTY_COMBINED_CAP - leadership_excess))
    summary["categories"] = {category["code"]: rounded(min(
        sum((items[item["code"]] for item in category["items"]), ZERO),
        category["max_score"])) for category in CATEGORIES}
    summary["categories"]["training"] = rounded_training_total(summary["categories"]["training"])
    summary["total"] = rounded(sum(summary["categories"].values(), ZERO))
    return summary


def _record_notice(record, records):
    category = ITEM_BY_CODE[record.item_code]["category"]
    if category == "career":
        return period_notice(record)
    if category == "work":
        try:
            year = int((record.input_data or {}).get("year") or 0)
        except (TypeError, ValueError):
            year = 0
        if not ASSESSMENT_SCHOOL_YEAR - 4 <= year <= ASSESSMENT_SCHOOL_YEAR:
            return f"{ASSESSMENT_SCHOOL_YEAR - 4}~{ASSESSMENT_SCHOOL_YEAR}학년도 밖의 점수라서 이번 평정에 반영하지 않습니다."
        return ""
    return CATEGORY_MODULES[category].record_notice(record, records)


def mark_selected_records(records, item_code):
    records = list(records)
    for record in records:
        record.is_score_selected = False
        record.is_completion_selected = False
        record.score_weight_percent = None
        record.applied_score = ZERO
        record.display_calculated_score = record.calculated_score
        record.rule_notice = _record_notice(record, records)
    if item_code == "work_performance":
        for index, record in enumerate(selected_work_performance_records(records)):
            record.is_score_selected = True
            record.score_weight_percent = (34, 33, 33)[index]
    elif item_code == "training_job":
        for index, record in enumerate(selected_training_job_records(records)):
            record.is_score_selected = index == 0
            record.is_completion_selected = index > 0
    elif item_code == "common_training_credit":
        for record, contribution in common_training_credit_contributions(records):
            record.applied_score = contribution
            record.is_score_selected = contribution > 0
    return records


def item_context(item_code, score_for_item):
    return {}
