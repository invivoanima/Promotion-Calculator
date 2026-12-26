"""제주특별자치도 2027 rule provider, checked against the 2026 평정업무 및 전보내신서 작성 요령.

See docs/reviews/2027-jeju-rules.md for sources and unresolved rules.
"""
from decimal import Decimal
from .catalog import CATEGORIES, CATEGORY_BY_CODE, ITEMS, ITEM_BY_CODE
from . import career, work, training, common_bonus, regional_bonus
from .periods import period_notice
from .policy import (
    ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, ISLAND_SPECIAL_COMBINED_CAP, RESEARCH_SCHOOL_COMBINED_CAP,
)
from .precision import ZERO, rounded, rounded_training_total
from .work import selected_work_performance_records
from .training import converted_training_score, training_job_record_score, eligible_training_job_records, selected_training_job_records
from .common_bonus import common_training_credit_contributions

REGION_CODE = "jeju"
RULE_YEAR = CURRENT_RULE_YEAR
RULE_DATE = "2027. 2. 28."
ROSTER_DATE = "2027. 3. 31."
REGIONAL_BONUS_AVAILABLE = True
VERIFICATION_STATUS = "manual_audited"
RULE_NOTICE = ""
# 합산 상한과 적용하는 순서. 앞의 항목부터 채움
COMBINED_LIMITS = (
    (ISLAND_SPECIAL_COMBINED_CAP, ("jeju_island_remote", "jeju_special_education")),
    (RESEARCH_SCHOOL_COMBINED_CAP, ("common_research_school", "jeju_designated_school")),
)
SUMMARY_ADJUSTED_ITEMS = {"jeju_special_education", "jeju_designated_school"}
# 2026년 화면의 교감 자격연수 성적은 1급 정교사 자격연수 성적으로 이어 쓰지 않는다.
GUEST_FALLBACK_EXCLUDED_ITEMS = ("training_qualification",)
SCORE_ITEM_TEMPLATE = "calc/new/region_score_item.html"
MANUAL_STATIC_PATH = ""
RESOURCE_NOTES = [
    {"badge": "근거 자료", "title": "2026 평정업무 및 전보내신서 작성 요령", "description": "제주특별자치도교육청이 안내한 작성 요령을 기준으로 계산합니다. 평정 기간은 2027.2.28.까지이며 경력 4쪽, 연수성적 12쪽, 가산점 17쪽부터 확인할 수 있습니다."},
    {"badge": "변경", "title": "자격연수 성적", "description": "교감 자격연수 대상자 순위명부 기준으로 바꾸어 1급 정교사 자격연수 성적에 0.025 계수를 적용합니다. 이전에 입력한 교감 자격연수 성적은 점수에 넣지 않으므로 1급 정교사 성적을 입력해주세요."},
    {"badge": "변경", "title": "직무연수 학점 가산점", "description": "학점당 0.02점, 연도별 4학점(0.08점), 전체 1점까지 인정합니다. 이전 기본 계산의 연 0.12점 대신 제주 기준을 적용했습니다."},
    {"badge": "신규", "title": "선택가산점", "description": "보직교사, 장학사·교육연구사, 도서·벽지, 한센병·특수교육, 연구학교, 교육활동 경력과 세 자녀 이상 가산점을 입력하고 총점에 반영합니다. 초등에 해당하는 항목만 더하여 최대 7.756점입니다."},
    {"badge": "통합 상한", "title": "함께 적용하는 상한", "description": "도서·벽지와 한센병·특수교육은 합하여 2점, 두 연구학교는 합하여 1.25점까지 인정합니다."},
    {"badge": "자격요건", "title": "교직 생애주기 직무연수", "description": "교감 자격연수 대상자는 학습지도와 생활인성지도 두 영역의 생애주기 직무연수를 이수해야 합니다. 미래 제주교육 리더십 연수로 대신할 수 있으며 총점에는 넣지 않습니다."},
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
