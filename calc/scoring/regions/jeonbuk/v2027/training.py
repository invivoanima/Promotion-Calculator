"""Jeonbuk 2027 teacher rules for vice-principal qualification nomination."""
from datetime import date
from decimal import Decimal
from calc.scoring.utils import clamp, decimal_value
from .catalog import ITEM_BY_CODE
from .periods import assessment_year, event_notice, is_after_assessment
from .policy import ASSESSMENT_DATE, JOB_TRAINING_START
from .precision import ZERO, rounded

QUALIFICATION_COEFFICIENT = Decimal("0.025")

DEGREE_SCORES = {
    "score_3": "3", "score_1_5": "1.5", "score_1": "1",
    "early_master_1_5": "1.5", "early_master_1": "1",
}
EARLY_MASTER_VARIANTS = {"early_master_1_5", "early_master_1"}
RESEARCH_SCORES = {
    "research_1_5": "1.5", "research_1_25": "1.25", "research_1_05": "1.05", "research_1": "1",
    "research_0_875": "0.875", "research_0_75": "0.75", "research_0_7": "0.7", "research_0_625": "0.625",
    "research_0_525": "0.525", "research_0_5": "0.5", "research_0_45": "0.45", "research_0_375": "0.375",
    "research_0_35": "0.35", "research_0_3": "0.3", "research_0_25": "0.25", "research_0_225": "0.225",
    "research_0_15": "0.15",
}


def converted_training_score(raw_score):
    raw = decimal_value(raw_score)
    if raw < 60:
        return ZERO
    if raw > 95:
        return Decimal("100")
    if raw > 90:
        return Decimal("95")
    if raw > 85:
        return Decimal("90")
    if raw >= 80:
        return Decimal("85")
    return Decimal("80")


def training_job_record_score(record):
    return rounded(Decimal("6") * converted_training_score((record.input_data or {}).get("value")) / 100)


def in_recognized_period(day):
    return bool(day) and JOB_TRAINING_START <= day <= ASSESSMENT_DATE


def eligible_training_job_records(records):
    return [record for record in records if in_recognized_period(record.event_date)
            and decimal_value((record.input_data or {}).get("extra_value")) >= 60
            and decimal_value((record.input_data or {}).get("value")) >= 60]


def selected_training_job_records(records):
    # One scored course plus two other completion courses, one per assessment year.
    best = {}
    for record in sorted(eligible_training_job_records(records), key=lambda record: (
            decimal_value((record.input_data or {}).get("value")), record.event_date or date.min,
            getattr(record, "id", None) or 0), reverse=True):
        best.setdefault(assessment_year(record.event_date), record)
    return list(best.values())[:3]


def selected_research_records(records):
    """Return the best award per assessment year and the recognized degree records.

    Awards without a date cannot be placed in an assessment year, so only the best
    one of them counts until the user enters the date.
    """
    awards, degrees = {}, []
    for record in records:
        if not record.calculated_score:
            continue
        if (record.input_data or {}).get("variant") in DEGREE_SCORES:
            degrees.append(record)
            continue
        year = assessment_year(record.event_date) if record.event_date else None
        if year not in awards or record.calculated_score > awards[year].calculated_score:
            awards[year] = record
    degrees.sort(key=lambda record: record.calculated_score, reverse=True)
    early_masters = [record for record in degrees if record.input_data.get("variant") in EARLY_MASTER_VARIANTS][:2]
    selected_degrees = degrees[:1]
    if sum((record.calculated_score for record in early_masters), ZERO) > sum(
        (record.calculated_score for record in selected_degrees), ZERO
    ):
        selected_degrees = early_masters
    return list(awards.values()) + selected_degrees


def calculate_record_score(record):
    data = record.input_data or {}
    if record.item_code == "training_qualification":
        raw = clamp(data.get("value"), upper="100")
        if raw < 60:
            return ZERO
        return rounded(Decimal("9") - (100 - max(raw, Decimal("80"))) * QUALIFICATION_COEFFICIENT)
    if record.item_code == "training_job":
        return training_job_record_score(record)
    if is_after_assessment(record.event_date):
        return ZERO
    return rounded(Decimal({**DEGREE_SCORES, **RESEARCH_SCORES}.get(data.get("variant"), "0")))


def calculate_item_score(item_code, records):
    if item_code == "training_qualification":
        return max((record.calculated_score for record in records), default=ZERO)
    if item_code == "training_job":
        selected = selected_training_job_records(records)
        if not selected:
            return ZERO
        return rounded(training_job_record_score(selected[0]) + Decimal("6") * (len(selected) - 1))
    return rounded(min(sum((record.calculated_score for record in selected_research_records(records)), ZERO),
                       ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    """Explain why a saved training record is not reflected, if it is not."""
    raw = decimal_value((record.input_data or {}).get("value"))
    if record.item_code == "training_qualification":
        if raw < 60:
            return "만점의 60% 미만인 성적은 평정하지 않습니다."
        if raw < 80:
            return "만점의 80% 미만인 성적은 80점으로 계산합니다."
        return ""
    if record.item_code == "training_job":
        if not in_recognized_period(record.event_date):
            return "2027년 평정의 인정 기간(2017.3.1.~2027.2.28.) 밖에 수료한 연수라서 점수에 반영하지 않습니다."
        if raw < 60:
            return "만점의 60% 미만인 성적은 평정하지 않습니다."
        year = assessment_year(record.event_date)
        same_year = [entry for entry in eligible_training_job_records(records) if assessment_year(entry.event_date) == year]
        if any(entry in same_year for entry in selected_training_job_records(records)) and not any(
                entry is record for entry in selected_training_job_records(records)):
            return "직무연수는 한 학년도에 1건만 평정하므로 점수가 가장 높은 연수만 반영합니다."
        return ""
    message = event_notice(record)
    if message or not record.calculated_score:
        return message
    is_degree = (record.input_data or {}).get("variant") in DEGREE_SCORES
    if not any(record is selected for selected in selected_research_records(records)):
        if is_degree:
            return "학위는 하나만 평정하므로 점수가 더 높은 학위만 반영했습니다."
        if record.event_date:
            return "같은 학년도의 연구대회 입상실적은 점수가 가장 높은 1건만 반영합니다."
    if not is_degree and not record.event_date:
        return "입상일이 없는 연구대회 실적은 그중 1건만 반영합니다. 수정에서 입상일을 입력해주세요."
    return ""


def validate_input(item, cleaned):
    errors = []
    if item["code"] == "training_job":
        if cleaned.get("event_date") and not in_recognized_period(cleaned["event_date"]):
            errors.append(("event_date", "2027년 평정에서는 2017.3.1.부터 2027.2.28.까지 수료한 연수만 인정됩니다."))
    if item["code"] == "training_research":
        variant = cleaned.get("variant")
        if variant and variant not in DEGREE_SCORES and not cleaned.get("event_date"):
            errors.append(("event_date", "연구대회는 학년도별로 1건만 반영하므로 입상일을 입력해주세요."))
    return errors
