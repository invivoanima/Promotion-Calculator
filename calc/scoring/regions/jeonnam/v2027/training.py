"""Jeonnam 2027 teacher rules for vice-principal qualification nomination."""

from decimal import Decimal
from calc.scoring.utils import decimal_value, clamp
from .periods import event_notice, is_after_assessment
from .precision import ZERO, rounded
from .catalog import ITEM_BY_CODE, JOB_TRAINING_START, JOB_TRAINING_END


from datetime import date

QUALIFICATION_RATE = Decimal("0.025")
# Promotion rule article 33(1): below 60% is not assessed, below 80% counts as 80%.
MINIMUM_SCORE = Decimal("60")
FLOOR_SCORE = Decimal("80")

DIRECT_VARIANT_SCORES = {'training_research': {'score_3': '3',
                       'score_1_5': '1.5',
                       'score_1': '1',
                       'early_master_1_5': '1.5',
                       'early_master_1': '1',
                       'research_1_5': '1.5',
                       'research_1_25': '1.25',
                       'research_1_05': '1.05',
                       'research_1': '1',
                       'research_0_875': '0.875',
                       'research_0_75': '0.75',
                       'research_0_7': '0.7',
                       'research_0_625': '0.625',
                       'research_0_525': '0.525',
                       'research_0_5': '0.5',
                       'research_0_45': '0.45',
                       'research_0_375': '0.375',
                       'research_0_35': '0.35',
                       'research_0_3': '0.3',
                       'research_0_25': '0.25',
                       'research_0_225': '0.225',
                       'research_0_15': '0.15',
                       'score_0_75': '0.75',
                       'score_0_7': '0.7',
                       'score_0_5': '0.5',
                       'score_0_45': '0.45',
                       'score_0_375': '0.375',
                       'score_0_3': '0.3',
                       'score_0_25': '0.25',
                       'score_0_225': '0.225',
                       'score_0_15': '0.15'}}


EARLY_MASTER_VARIANTS = {"early_master_1_5", "early_master_1"}
DEGREE_VARIANTS = {"score_3", "score_1_5", "score_1"} | EARLY_MASTER_VARIANTS


def converted_training_score(raw_score):
    raw_score = decimal_value(raw_score)
    if raw_score < MINIMUM_SCORE:
        return ZERO
    if raw_score > 95:
        return Decimal("100")
    if raw_score > 90:
        return Decimal("95")
    if raw_score > 85:
        return Decimal("90")
    return Decimal("85")


def training_job_record_score(record):
    """Convert one job-training raw score to its six-point contribution."""
    raw_score = (record.input_data or {}).get("value")
    return rounded(Decimal("6") * converted_training_score(raw_score) / Decimal("100"))


def in_recognized_period(completion_date):
    return bool(completion_date) and JOB_TRAINING_START <= completion_date <= JOB_TRAINING_END


def record_notice(record):
    """Explain why a saved training record is not reflected as entered."""
    raw_score = decimal_value((record.input_data or {}).get("value"))
    if record.item_code == "training_qualification":
        if raw_score < MINIMUM_SCORE:
            return "만점의 60% 미만인 성적은 평정하지 않습니다."
        if raw_score < FLOOR_SCORE:
            return "만점의 80% 미만인 성적은 80점으로 계산합니다."
        return ""
    if record.event_date and not in_recognized_period(record.event_date):
        return "2027년 평정의 인정 기간(2017.3.1.~2027.2.28.) 밖에 수료한 연수라서 점수에 반영하지 않습니다."
    if raw_score < MINIMUM_SCORE:
        return "만점의 60% 미만인 성적은 평정하지 않습니다."
    return ""


def eligible_training_job_records(records):
    """Return recognized 60+ hour courses completed in the 2027 ten-year window."""
    recognized = []
    for record in records:
        data = record.input_data or {}
        hours = decimal_value(data.get("extra_value"))
        if (
            in_recognized_period(record.event_date)
            and hours >= Decimal("60")
            and decimal_value(data.get("value")) >= MINIMUM_SCORE
        ):
            recognized.append(record)
    return recognized


def selected_training_job_records(records):
    """Return one scored course, then up to two other courses for completion credit."""
    return sorted(
        eligible_training_job_records(records),
        key=lambda record: (
            decimal_value((record.input_data or {}).get("value")),
            record.event_date or date.min,
            getattr(record, "id", None) or 0,
        ),
        reverse=True,
    )[:3]


def competition_school_year(day):
    """Return the school year of an award; it was the calendar year until 2015."""
    if day.year <= 2015:
        return day.year
    if day <= date(2017, 2, 28):
        return 2016
    return day.year if day.month >= 3 else day.year - 1


def selected_research_records(records):
    """Return the best award per school year and the recognized degree records.

    Awards without a date cannot be placed in a school year, so only the best
    one of them counts until the user enters the date.
    """
    awards, degrees = {}, []
    for record in records:
        if not record.calculated_score:
            continue
        if (record.input_data or {}).get("variant") in DEGREE_VARIANTS:
            degrees.append(record)
            continue
        year = competition_school_year(record.event_date) if record.event_date else None
        if year not in awards or record.calculated_score > awards[year].calculated_score:
            awards[year] = record
    degrees.sort(key=lambda record: record.calculated_score, reverse=True)
    early_masters = [
        record for record in degrees if record.input_data.get("variant") in EARLY_MASTER_VARIANTS
    ][:2]
    best_degree = degrees[:1]
    if sum((record.calculated_score for record in early_masters), ZERO) > sum(
        (record.calculated_score for record in best_degree), ZERO
    ):
        best_degree = early_masters
    return list(awards.values()) + best_degree


def research_notices(records):
    """Pair each research record needing attention with its explanation."""
    records = list(records)
    selected = {id(record) for record in selected_research_records(records)}
    notices = []
    for record in records:
        is_degree = (record.input_data or {}).get("variant") in DEGREE_VARIANTS
        message = event_notice(record)
        if not message and record.calculated_score and id(record) not in selected:
            if is_degree:
                message = "학위는 하나만 평정하므로 점수가 더 높은 학위만 반영했습니다."
            elif record.event_date:
                message = "같은 학년도의 연구대회 입상실적은 점수가 가장 높은 1건만 반영합니다."
            else:
                message = "입상일이 없는 연구대회 실적은 그중 1건만 반영합니다. 수정에서 입상일을 입력해주세요."
        elif not message and record.calculated_score and not is_degree and not record.event_date:
            message = "같은 학년도의 다른 입상실적과 겹치는지 확인할 수 있도록 수정에서 입상일을 입력해주세요."
        if message:
            notices.append((record, message))
    return notices


def calculate_record_score(record):
    data = record.input_data or {}
    if record.item_code == "training_qualification":
        raw = clamp(data.get("value"), upper="100")
        if raw < MINIMUM_SCORE:
            return ZERO
        return rounded(Decimal("9") - (Decimal("100") - max(raw, FLOOR_SCORE)) * QUALIFICATION_RATE)
    if record.item_code == "training_job":
        return training_job_record_score(record)
    if is_after_assessment(record.event_date):
        return ZERO
    return rounded(Decimal(DIRECT_VARIANT_SCORES[record.item_code].get(data.get("variant", "default"), "0")))


def calculate_item_score(item_code, records):
    if item_code == "training_qualification":
        return rounded(max((record.calculated_score for record in records), default=ZERO))
    if item_code == "training_job":
        selected = selected_training_job_records(records)
        if not selected:
            return ZERO
        # The scored course is not counted again as a completion (manual pp. 27, 35, 65-66).
        return rounded(training_job_record_score(selected[0]) + Decimal("6") * (len(selected) - 1))
    return rounded(min(sum((record.calculated_score for record in selected_research_records(records)), ZERO), ITEM_BY_CODE[item_code]["max_score"]))


def validate_input(item, cleaned):
    errors = []
    if item["code"] == "training_job":
        completion_date = cleaned.get("event_date")
        hours = cleaned.get("extra_value")
        if completion_date and not in_recognized_period(completion_date):
            errors.append(("event_date", "2027년 평정에서는 2017.3.1.부터 2027.2.28.까지 수료한 연수만 인정됩니다."))
        if hours is not None and hours < 60:
            errors.append(("extra_value", "60시간 이상 직무연수만 인정됩니다."))
    if item["code"] == "training_research":
        variant = cleaned.get("variant")
        if variant and variant not in DEGREE_VARIANTS and not cleaned.get("event_date"):
            errors.append(("event_date", "연구대회는 학년도별로 1건만 반영하므로 입상일을 입력해주세요."))
    return errors
