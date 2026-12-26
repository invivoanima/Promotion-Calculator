"""Sejong 2027 regional bonus rules (승진가산점 평정 규정 별표 1~4, 초등 적용 항목)."""
from datetime import date
from decimal import Decimal
from calc.scoring.utils import clamp
from .catalog import ITEM_BY_CODE
from .periods import assessment_year, event_notice, period_notice, period_months_days, period_score_in_windows, record_year
from .policy import ASSESSMENT_DATE, REGIONAL_BONUS_START
from .precision import ZERO, rounded

OLD_RULE_END = date(2015, 12, 31)
OUTSIDE_ISLAND_VARIANTS = {"other_ga", "other_na", "other_da", "other_ra"}
OUTSIDE_ISLAND_CAP = Decimal("1.4")
SSANGNYU_ISLAND_END = date(2018, 2, 28)

PERIOD_WINDOWS = {
    "sejong_designated_research": {
        "designated": [(REGIONAL_BONUS_START, ASSESSMENT_DATE, ("0.01", "0.00033"))],
        "practice_sejong": [(REGIONAL_BONUS_START, date(2017, 2, 28), ("0.01", "0.00033"))],
        "practice_other": [(REGIONAL_BONUS_START, OLD_RULE_END, ("0.01", "0.00033"))],
        "practice_partner": [(REGIONAL_BONUS_START, OLD_RULE_END, ("0.005", "0.00017"))],
    },
    "sejong_leadership": {"default": [(REGIONAL_BONUS_START, ASSESSMENT_DATE, ("0.021", "0.0007"))]},
    "sejong_island_remote": {
        "sejong_ga": [(REGIONAL_BONUS_START, SSANGNYU_ISLAND_END, ("0.125", "0.00416"))],
        "sejong_na": [(REGIONAL_BONUS_START, SSANGNYU_ISLAND_END, ("0.096", "0.00319"))],
        "sejong_da": [(REGIONAL_BONUS_START, SSANGNYU_ISLAND_END, ("0.067", "0.00223"))],
        "sejong_ra": [(REGIONAL_BONUS_START, SSANGNYU_ISLAND_END, ("0.038", "0.00126"))],
        "other_ga": [(REGIONAL_BONUS_START, OLD_RULE_END, ("0.042", "0.0014"))],
        "other_na": [(REGIONAL_BONUS_START, OLD_RULE_END, ("0.034", "0.00113"))],
        "other_da": [(REGIONAL_BONUS_START, OLD_RULE_END, ("0.025", "0.00083"))],
        "other_ra": [(REGIONAL_BONUS_START, OLD_RULE_END, ("0.017", "0.00056"))],
    },
    "sejong_rural": {
        "grade_ga": [(REGIONAL_BONUS_START, ASSESSMENT_DATE, ("0.02", "0.00067"))],
        "grade_na": [(REGIONAL_BONUS_START, ASSESSMENT_DATE, ("0.018", "0.0006"))],
        "grade_da": [(REGIONAL_BONUS_START, ASSESSMENT_DATE, ("0.016", "0.00053"))],
        # 라급지는 2021.3.1.과 2023.3.1.에 배점이 바뀜
        "grade_ra": [
            (REGIONAL_BONUS_START, date(2021, 2, 28), ("0.014", "0.00047")),
            (date(2021, 3, 1), date(2023, 2, 28), ("0.01", "0.00033")),
            (date(2023, 3, 1), ASSESSMENT_DATE, ("0.012", "0.0004")),
        ],
    },
    "sejong_neulbeot": {"default": [(date(2022, 3, 1), ASSESSMENT_DATE, ("0.005", "0.00017"))]},
}

# 보직교사·교육전문직원: 기본경력 5년 다음에 초과경력 5년
LEADERSHIP_BASE_MONTHS = 60
LEADERSHIP_BASE_CAP = Decimal("1.25")
LEADERSHIP_EXCESS_RATE = (Decimal("0.007"), Decimal("0.0002"))
LEADERSHIP_EXCESS_CAP = Decimal("0.42")

CAPACITY_TRAINING_YEARS = (2013, 2015)
CAPACITY_TRAINING_RATES = {"online": Decimal("0.01"), "offline": Decimal("0.02")}
# 원격연수와 집합연수 각각의 1년 상한. 둘을 합한 1년 상한은 0.08점
CAPACITY_TRAINING_ANNUAL_CAP = Decimal("0.04")

CONTEST_SCORES = {"grade_1": Decimal("0.3"), "grade_2": Decimal("0.25"), "grade_3": Decimal("0.2")}
CONTEST_END = date(2021, 2, 28)


def _variant(record):
    return (record.input_data or {}).get("variant") or "default"


def _windows(record):
    return PERIOD_WINDOWS[record.item_code].get(_variant(record), [])


def leadership_score(records):
    """Pool every period, then score the first five years and the next five."""
    base = ZERO
    months = days = 0
    for record in records:
        base += period_score_in_windows(record, PERIOD_WINDOWS["sejong_leadership"]["default"])
        if not record.start_date or not record.end_date:
            continue
        period_months, period_days = period_months_days(
            max(record.start_date, REGIONAL_BONUS_START), min(record.end_date, ASSESSMENT_DATE))
        months += period_months
        days += period_days
    months += days // 30
    days %= 30
    if months < LEADERSHIP_BASE_MONTHS:
        return min(base, LEADERSHIP_BASE_CAP)
    month_rate, day_rate = LEADERSHIP_EXCESS_RATE
    excess = (months - LEADERSHIP_BASE_MONTHS) * month_rate + days * day_rate
    return LEADERSHIP_BASE_CAP + min(excess, LEADERSHIP_EXCESS_CAP)


def in_capacity_training_years(year):
    return CAPACITY_TRAINING_YEARS[0] <= year <= CAPACITY_TRAINING_YEARS[1]


def in_contest_period(day):
    return bool(day) and REGIONAL_BONUS_START <= day <= CONTEST_END


def selected_contest_records(records):
    """Only one entry per year is recognized, so keep the best award of each year."""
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
    if code == "sejong_leadership":
        return rounded(leadership_score([record]))
    if code in PERIOD_WINDOWS:
        return rounded(period_score_in_windows(record, _windows(record)))
    if code == "sejong_capacity_training":
        if not in_capacity_training_years(record_year(record)):
            return ZERO
        credits = clamp((record.input_data or {}).get("value")) // 1
        return rounded(credits * CAPACITY_TRAINING_RATES.get(_variant(record), ZERO))
    if not in_contest_period(record.event_date):
        return ZERO
    return rounded(CONTEST_SCORES.get(_variant(record), ZERO))


def calculate_item_score(item_code, records):
    if item_code == "sejong_leadership":
        score = leadership_score(records)
    elif item_code == "sejong_island_remote":
        outside = sum((r.calculated_score for r in records if _variant(r) in OUTSIDE_ISLAND_VARIANTS), ZERO)
        inside = sum((r.calculated_score for r in records if _variant(r) not in OUTSIDE_ISLAND_VARIANTS), ZERO)
        score = min(outside, OUTSIDE_ISLAND_CAP) + inside
    elif item_code == "sejong_capacity_training":
        yearly = {}
        for record in records:
            key = (record_year(record), _variant(record))
            yearly[key] = yearly.get(key, ZERO) + record.calculated_score
        score = sum((min(value, CAPACITY_TRAINING_ANNUAL_CAP) for value in yearly.values()), ZERO)
    elif item_code == "sejong_practice_contest":
        score = sum((record.calculated_score for record in selected_contest_records(records)), ZERO)
    else:
        score = sum((record.calculated_score for record in records), ZERO)
    return rounded(min(score, ITEM_BY_CODE[item_code]["max_score"]))


def record_notice(record, records):
    code = record.item_code
    if code in PERIOD_WINDOWS:
        windows = _windows(record)
        if not windows:
            return "구분을 확인할 수 없어 점수에 반영하지 않습니다. 수정에서 구분을 다시 선택해주세요."
        return period_notice(record, windows[0][0], windows[-1][1])
    if code == "sejong_capacity_training":
        if not in_capacity_training_years(record_year(record)):
            return "2013~2015년에 이수한 연수만 인정하므로 점수에 반영하지 않습니다."
        return ""
    message = event_notice(record)
    if message:
        return message
    if not in_contest_period(record.event_date):
        return "2013.1.1.~2021.2.28.의 입상실적만 인정하므로 점수에 반영하지 않습니다."
    if record.calculated_score and not any(record is selected for selected in selected_contest_records(records)):
        return "한 학년도에 한 분야 1회만 인정하므로 같은 학년도에서 점수가 가장 높은 1건만 반영합니다."
    return ""


def validate_input(item, cleaned):
    code = item["code"]
    if code == "sejong_practice_contest" and cleaned.get("event_date") and not in_contest_period(cleaned["event_date"]):
        return [("event_date", "2013.1.1.부터 2021.2.28.까지의 입상실적만 인정됩니다.")]
    if code == "sejong_capacity_training" and cleaned.get("value") is not None and cleaned["value"] % 1:
        return [("value", "연수마다 15시간당 1학점으로 계산하고 남는 시간은 버린 정수로 입력해주세요.")]
    if code in PERIOD_WINDOWS and cleaned.get("start_date") and cleaned.get("end_date"):
        windows = PERIOD_WINDOWS[code].get(cleaned.get("variant") or "default")
        if windows and (cleaned["end_date"] < windows[0][0] or cleaned["start_date"] > windows[-1][1]):
            return [("start_date", "인정 기간 밖입니다. 화면의 배점표와 안내에서 인정 기간을 확인해주세요.")]
    return []
