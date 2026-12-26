"""Complete Jeonnam 2027 rule provider, including common bonus policy.

Applies the 2027 manual changes on top of the audited 2026 behaviour. See
docs/reviews/2027-jeonnam-rules.md for sources and unresolved rules.
"""

from decimal import Decimal
from .catalog import CATEGORIES, CATEGORY_BY_CODE, ITEM_BY_CODE, ITEMS, CURRENT_RULE_YEAR
from . import career, work, training, common_bonus, regional_bonus
from .precision import ZERO, rounded
from .work import selected_work_performance_records
from .periods import period_notice
from .training import converted_training_score, training_job_record_score, eligible_training_job_records, selected_training_job_records
from .common_bonus import common_training_credit_contributions

REGION_CODE = "jeonnam"
REGIONAL_BONUS_AVAILABLE = True
VERIFICATION_STATUS = "manual_audited"
RULE_NOTICE = ""
SUMMARY_ADJUSTED_ITEMS = {"jeonnam_designated_research"}
RESEARCH_SCHOOL_COMBINED_MAX = Decimal("1.25")
RULE_YEAR = CURRENT_RULE_YEAR
RULE_DATE = "2027. 2. 28."
ROSTER_DATE = "2027. 3. 31."
MANUAL_STATIC_PATH = "calc/manuals/jeonnam-2027.pdf"
REFERENCE_FILES = [
    {
        "title": "2026 도서·벽지학교, 농·어촌교육진흥학교 및 시지역균형발전학교 지정 일람",
        "description": "학교별 지정일과 급지 변동을 확인하는 자료입니다. 가산점 경력을 입력할 때 이 급지를 선택하세요.",
        "static_path": "calc/manuals/jeonnam-2026-designated-schools.pdf",
    },
    {
        "title": "2027학년도 학교인사급지 일람표 (전남 유·초등)",
        "description": "학교별 인사급지(a~j)를 확인하는 자료입니다. 인사급지와 표에 적힌 점수는 계산기에 입력하는 가산점 급지·배점과 다릅니다.",
        "static_path": "calc/manuals/jeonnam-2027-personnel-grades.pdf",
    },
]
SCORE_ITEM_TEMPLATE = "calc/regions/jeonnam/v2027/score_item.html"
RESOURCE_NOTES = [
    {"badge": "변경", "title": "농어촌교육진흥학교", "description": "2026.3.1. 이후 경력은 1~6급지 새 배점을 적용합니다. 기본·추가경력 구분은 없어지고 상한은 1.0점입니다."},
    {"badge": "신설", "title": "시지역균형발전학교", "description": "2026.3.1. 이후 목포·여수·순천 동지역 지정 학교의 근무경력을 농어촌교육진흥학교 4~6급지와 같은 배점으로 인정합니다."},
    {"badge": "변경", "title": "직무연수 인정 기간", "description": "2017.3.1.부터 2027.2.28.까지 수료한 연수만 인정합니다. 그 이전 연수는 점수에서 빠집니다. 성적용 1건과 이수실적용 2건을 따로 반영하므로 만점에는 3건이 필요합니다."},
    {"badge": "변경", "title": "근무성적 대상 연도", "description": "2022~2026학년도 중 가중치를 적용한 결과가 가장 높은 3개 학년도를 반영합니다."},
    {"badge": "삭제", "title": "선택가산점 5번", "description": "2018.9.1. 삭제되어 6번 기타 교육활동 항목으로 이동한 흔적만 표시합니다."},
    {"badge": "초등 제외", "title": "선택가산점 9·10번", "description": "학급 담임 경력과 도서·벽지 대체 가산점은 초등 계산 대상이 아닙니다."},
    {"badge": "자격요건", "title": "한국사 능력 검정·연수", "description": "총점이 아닌 교감 자격연수 응시요건으로 별도 관리합니다."},
]
CATEGORY_MODULES = {
    "career": career, "work": work, "training": training,
    "common_bonus": common_bonus, "regional_bonus": regional_bonus,
}


def calculate_record_score(record):
    item = ITEM_BY_CODE[record.item_code]
    if item.get("input_disabled"):
        return ZERO
    return CATEGORY_MODULES[item["category"]].calculate_record_score(record)


def calculate_item_score_from_records(item_code, records):
    item = ITEM_BY_CODE[item_code]
    records = list(records)
    if not records or item.get("input_disabled"):
        return ZERO
    return CATEGORY_MODULES[item["category"]].calculate_item_score(item_code, records)


def validate_input(item, cleaned):
    if item["category"] == "training":
        return training.validate_input(item, cleaned)
    if item["category"] == "regional_bonus":
        return regional_bonus.validate_input(item, cleaned)
    return []


def finalize_summary(summary, record_map):
    """Region-owned category limits and cross-category adjustments live here."""
    items = summary["items"]
    common = items["common_research_school"]
    designated = items["jeonnam_designated_research"]
    items["jeonnam_designated_research"] = rounded(min(
        designated, max(RESEARCH_SCHOOL_COMBINED_MAX - common, ZERO),
    ))
    summary["categories"] = {
        category["code"]: rounded(min(
            sum((summary["items"][item["code"]] for item in category["items"]), ZERO),
            category["max_score"],
        )) for category in CATEGORIES
    }
    summary["total"] = rounded(sum(summary["categories"].values(), ZERO))
    return summary


def mark_selected_records(records, item_code):
    records = list(records)
    for record in records:
        record.is_score_selected = False
        record.is_completion_selected = False
        record.score_weight_percent = None
        record.applied_score = Decimal("0")
        record.display_calculated_score = record.calculated_score
        record.professional_legacy_unclassified = (
            item_code == "jeonnam_professional_activity"
            and (record.input_data or {}).get("variant") == "regular"
        )
        record.rule_notice = ""
    if item_code == "work_performance":
        weights = (34, 33, 33)
        for index, record in enumerate(selected_work_performance_records(records)):
            record.is_score_selected = True
            record.score_weight_percent = weights[index]
    elif item_code == "training_qualification":
        for record in records:
            record.rule_notice = training.record_notice(record)
    elif item_code == "training_job":
        selected = selected_training_job_records(records)
        for record in records:
            record.display_calculated_score = training_job_record_score(record)
            record.rule_notice = training.record_notice(record)
        for index, record in enumerate(selected):
            record.is_score_selected = index == 0
            record.is_completion_selected = index > 0
    elif item_code == "training_research":
        for record, message in training.research_notices(records):
            record.rule_notice = message
    elif item_code == "career_history":
        for record in records:
            record.rule_notice = period_notice(record)
    elif item_code == "common_training_credit":
        for record, contribution in common_training_credit_contributions(records):
            record.applied_score = contribution
            record.is_score_selected = contribution > 0
    if ITEM_BY_CODE[item_code]["category"] == "common_bonus":
        for record in records:
            record.rule_notice = common_bonus.record_notice(record)
    elif ITEM_BY_CODE[item_code]["category"] == "regional_bonus":
        for record in records:
            record.rule_notice = regional_bonus.record_notice(record)
        for record in regional_bonus.repeated_single_use_records(records):
            record.rule_notice = "이 실적은 1회만 인정하므로 0.25점을 한 번만 반영합니다."
    return records



def item_context(item_code, score_for_item):
    if item_code not in {"training_qualification", "jeonnam_leadership"}:
        return {}
    qualification_score = score_for_item("training_qualification")
    return {
        "qualification_score": qualification_score,
        "qualification_gap": max(Decimal("9") - qualification_score, ZERO),
    }
