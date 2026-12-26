"""현재 프로젝트의 계산값을 읽기 전용으로 재현한다. 실제 기록 저장·DB 조회 없음.

저장소의 가상환경에서 실행한다. stdout JSON 외에는 파일을 쓰지 않는다.
실행: .venv/Scripts/python.exe docs/reviews/claude-crosscheck-2026-10-20/reproduce_current.py
"""
from datetime import date
from decimal import Decimal
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "promocalc.settings")
import django
django.setup()

from calc.models import ScoreRecord
from calc.scoring.registry import ACTIVE_RULE_YEARS
from calc.services import calculate_item_score_from_records, score_summary_from_records

# 2026년 규칙을 재현한다. 앱의 전남 기본 연도는 2027년이다.
ACTIVE_RULE_YEARS["jeonnam"] = 2026


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data})


def item(code, records):
    return calculate_item_score_from_records(code, records, region_code="jeonnam")


def main():
    qualification = "training_qualification"
    research = "training_research"
    professional = "jeonnam_professional_activity"
    job = "training_job"
    courses = [record(job, event=date(2025, 5, 1), value="95", extra_value="60"),
               record(job, event=date(2025, 7, 1), value="88", extra_value="60")]
    combined = {
        "common_research_school": [record("common_research_school", start=date(2010, 3, 1), end=date(2016, 2, 29))],
        "jeonnam_designated_research": [record("jeonnam_designated_research", "superintendent", date(2016, 3, 1), date(2021, 2, 28))],
    }
    leadership = {
        qualification: [record(qualification, value="98")],
        "jeonnam_leadership": [record("jeonnam_leadership", variant, date(2016, 3, 1), date(2026, 2, 28))
                              for variant in ["leadership_base", "leadership_supplement"]],
    }
    output = {
        "provenance": "2026-10-20 accepted-five implementation; unsaved synthetic records only",
        "accepted": {
            "career_15_year_ga": item("career_history", [record("career_history", "base_ga", date(2011, 3, 1), date(2026, 2, 28))]),
            "certificates_combined_cap": item(professional, [record(professional, "certificate_1"), record(professional, "certificate_2")]),
            "school_power_cap": item(professional, [record(professional, "school_power", value="10")]),
            "rural_past_period_using_existing_grade": item("jeonnam_rural", [record("jeonnam_rural", "rural_3", date(2012, 3, 1), date(2013, 2, 28))]),
            "youth_early_period": item(professional, [record(professional, "youth", date(2010, 3, 1), date(2011, 2, 28))]),
            "research_adjusted_item": score_summary_from_records(combined, region_code="jeonnam")["items"]["jeonnam_designated_research"],
            "nomination_qualification_90": item(qualification, [record(qualification, value="90")]),
        },
        "deferred_current_behavior_not_expected_regulatory_values": {
            "qualification_70": item(qualification, [record(qualification, value="70")]),
            "qualification_55": item(qualification, [record(qualification, value="55")]),
            "qualification_empty": item(qualification, []),
            "job_one_and_two_courses": [item(job, courses[:1]), item(job, courses)],
            "work_only_one_entered_year": item("work_performance", [record("work_performance", year="2025", value="95")]),
            "work_top_raw_vs_best_weighted_case": item("work_performance", [record("work_performance", year=str(year), value=value)
                           for year, value in [(2025, "99"), (2024, "100"), (2023, "100"), (2022, "98.99"), (2021, "0")]]),
            "two_degrees_without_historic_exception": item(research, [record(research, "score_1_5"), record(research, "score_1")]),
            "research_two_undated": item(research, [record(research, "research_1_5"), record(research, "research_1")]),
            "research_2016_special_year": item(research, [record(research, "research_1_5", event=date(2016, 1, 20)), record(research, "research_1", event=date(2016, 8, 20))]),
            "competition_single_record_quantity_two": item(professional, [record(professional, "competition_gold", event=date(2024, 4, 1), value="2")]),
            "good_lesson_four_in_one_month": item("jeonnam_good_lesson", [record("jeonnam_good_lesson", "regional", event=date(2024, 4, day)) for day in [1, 2, 3, 4]]),
            "leadership_with_qualification_98": score_summary_from_records(leadership, region_code="jeonnam")["items"]["jeonnam_leadership"],
            "qualification_six_decimal_precision": item(qualification, [record(qualification, value="90.1234")]),
        },
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
