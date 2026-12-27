"""프로젝트 루트에서 가상 기록으로 검토를 재현합니다. DB를 사용하지 않습니다."""
import os
import sys
import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

import django

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "promocalc.settings")
django.setup()

from calc.forms import ScoreRecordInputForm
from calc.services import get_ruleset, score_summary_from_records, ScoreRecord
from calc.scoring.registry import ACTIVE_RULE_YEARS

heads = {
    "seoul": ("leadership", "default", ".252"),
    "busan": ("head", "head", ".252"),
    "daegu": ("head", "default", ".18"),
    "daejeon": ("leadership", "head_teacher", ".252"),
    "ulsan": ("leadership", "head", ".252"),
    "sejong": ("leadership", "default", ".252"),
    "gangwon": ("head", "default", ".162"),
    "chungbuk": ("leadership", "default", ".18"),
    "jeonbuk": ("head", "default", ".216"),
    "jeonnam": ("leadership", "leadership_base", ".144"),
    "jeju": ("head", "default", ".252"),
}
rows = []
q = "training_qualification"
j = "training_job"
w = "work_performance"
t = "common_training_credit"
b = "common_research_school"
a = "career_history"


def period(variant="default", start="2026-03-01", end="2027-02-28"):
    return dict(variant=variant, start_date=start, end_date=end)


def check(name, expected, data, kind="기본"):
    records = {}
    for code, inputs in data.items():
        item = get_ruleset(c).ITEM_BY_CODE[code]
        records[code] = []
        for inp in inputs:
            form = ScoreRecordInputForm(item, data={"label": "검토", "institution": "검토", **inp})
            if not form.is_valid():
                if kind != "기간검증" or set(form.errors) != {"event_date"}:
                    raise ValueError((c, name, code, form.errors.as_text()))
                record = ScoreRecord(item_code=code, event_date=date.fromisoformat(inp["event_date"]),
                                     input_data={"value": str(inp["value"]), "extra_value": "60"})
                records[code].append(record)
                name += " (신규 거절, 기존 재계산)"
                continue
            record = form.apply_to_record(ScoreRecord(item_code=code))
            records[code].append(record)
    result = score_summary_from_records(records, region_code=c)
    actual = result["total"]
    delta = "" if expected is None else actual - Decimal(expected)
    rows.append([c, result["rule_year"], kind, name, expected, str(actual), str(delta)])


for c, year in ACTIVE_RULE_YEARS.items():
    full = year == 2027
    check("기본 가 15년 + 초과 가 5년", "70", {a: [
        period("base_ga", "2011-03-01", "2026-02-28"),
        period("excess_ga", "2006-03-01", "2011-02-28")]})
    check("근평 5년 중 유리한 3년", "96.04", {w: [
        dict(year=year-i, value=v) for i, v in enumerate([100, 80, 96, 92, 85], 1)]})
    if full:
        for case, values, expected in [
            ("근평 가중치 적용 후 최적 조합", ["96", "100", "95.99", "95.98", "95.97"], "97.350"),
            ("근평 소수점 처리", ["99.99", "99", "99", "98", "97"], "99.337"),
        ]:
            check(case, expected, {w: [dict(year=year-i, value=v)
                                        for i, v in enumerate(values, 1)]}, "가중치")
    check("자격 90", "8.75" if full else "8.5", {q: [dict(value=90)]})
    check("자격 70", "8.5" if full else "8", {q: [dict(value=70)]})
    check("자격 59", "0", {q: [dict(value=59)]})
    for value, score in [(85, "5.1"), (90, "5.4"), (95, "5.7"), (96, "6")]:
        check(f"직무 {value}", score, {j: [dict(value=value, extra_value=60, event_date="2025-05-01")]})
    check("직무 3개 학년도", "18", {j: [
        dict(value=96, extra_value=60, event_date=f"{y}-05-01") for y in [2023, 2024, 2025]]})
    check("연구학교 12개월", ".216", {b: [period("default", "2024-03-01", "2025-02-28")]})
    check("연수 6학점", ".08" if full or c in ("gyeongnam", "gyeonggi") else None,
          {t: [dict(year=2024, value=6)]}, "구판" if c == "gyeonggi" else "학점")
    check("같은 학년도 학폭 실적 2건", ".1", {"common_school_violence": [dict(year=2024)] * 2})
    check("연구대회 같은 학년도 2건", "1.5", {"training_research": [
        dict(variant="research_1_5", event_date="2024-05-01"),
        dict(variant="research_1", event_date="2025-01-01")]})
    check("연수 학점 총상한", ".8" if c == "jeonnam" else "1", {t: [
        dict(year=y, value=4) for y in range(2012, 2025)]})
    if c == "gyeongnam":
        check("2016년 2월 직무 60시간", "6", {j: [dict(value=100, extra_value=60, event_date="2016-02-15")]}, "기간검증")
    if not full:
        continue
    check("동일 시간 분할 자격 80·100", "8.75" if c != "chungbuk" else None,
          {q: [dict(value=80), dict(value=100)]}, "분할")
    check("직무 시작일", "6", {j: [dict(value=96, extra_value=60, event_date="2017-03-01")]})
    check("직무 종료일", "6", {j: [dict(value=96, extra_value=60, event_date="2027-02-28")]})
    suffix, variant, score = heads[c]
    check("보직 12개월", score, {c + "_" + suffix: [period(variant)]}, "선택")
    check("근평 2024년 실제 미평정", "98.02" if c != "chungbuk" else None,
          {w: [dict(year=y, value=v) for y, v in [(2022, 86), (2023, 96), (2025, 100), (2026, 87)]]}, "보정")
    check("기간 밖 직무 이력", "0", {j: [dict(value=100, extra_value=60, event_date="2017-02-28")]}, "기간검증")
    if c == "jeonnam":
        check("농어촌 1급지 12개월", ".1368", {"jeonnam_rural": [period("rural_2026_1")]}, "선택")
        check("도서 가 + 농어촌 1급지 중복", "2.004", {"jeonnam_rural": [period("rural_2026_1")],
              "jeonnam_island_remote": [period("island_ga")]}, "중복")
        check("기본 없이 보직 추가만 12개월", "0", {"jeonnam_leadership": [period("leadership_supplement")]}, "선행조건")
    if c == "jeonbuk":
        check("도서 가 + 읍 중복", ".636", {"jeonbuk_island_remote": [period("grade_ga")],
              "jeonbuk_rural": [period("town")]}, "중복")
        check("같은 학년도 직무 3건", "6", {j: [
            dict(value=96, extra_value=60, event_date=f"2025-0{m}-01") for m in (3, 5, 8)]}, "연도제한")
        check("보직 8년", "1.5", {"jeonbuk_head": [period("default", "2019-03-01")]}, "기간제한")
    if c == "chungbuk":
        check("보직 + 교무기획 중복", ".18", {"chungbuk_leadership": [period()],
              "chungbuk_duty": [period("academic_planning")]}, "중복")
    if c == "sejong":
        check("편람 4쪽 2016.7.2~12.31", "2.120", {a: [period("base_ga", "2016-07-02", "2016-12-31")]}, "기간예시")

with Path(__file__).with_suffix(".csv").open("w", newline="", encoding="utf-8-sig") as output:
    writer = csv.writer(output)
    writer.writerow(["지역", "연도", "구분", "시나리오", "비교값", "서버값", "서버값-비교값"])
    writer.writerows(rows)
print(len(rows))
for row in rows:
    if row[-1] and Decimal(row[-1]) and row[2] not in ("분할", "보정"):
        print(*row)

