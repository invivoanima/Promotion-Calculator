"""프로젝트 루트에서 가상 기록으로 검토를 재현합니다. DB를 사용하지 않습니다."""
import csv
import os
import sys
from calendar import monthrange
from decimal import Decimal
from pathlib import Path

import django

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "promocalc.settings")
django.setup()

from calc.forms import ScoreRecordInputForm
from calc.services import get_ruleset, score_summary_from_records, ScoreRecord
from calc.scoring.registry import ACTIVE_RULE_YEARS

rows = []
j = "training_job"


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
                raise ValueError((c, name, code, form.errors.as_text()))
            record = form.apply_to_record(ScoreRecord(item_code=code))
            records[code].append(record)
    result = score_summary_from_records(records, region_code=c)
    actual = result["total"]
    delta = "" if expected is None else actual - Decimal(expected)
    rows.append([c, result["rule_year"], kind, name, expected, str(actual), str(delta)])



def school_year(variant, y, short=False):
    last = 28 if short else monthrange(y+1, 2)[1]
    return period(variant, f"{y}-03-01", f"{y+1}-02-{last}")

for c, year in ACTIVE_RULE_YEARS.items():
    for value in ["60", "70", "79", "79.99", "80", "85"]:
        check("직무 " + value, None, {j:[dict(value=value, extra_value=60, event_date="2024-10-01")]}, "환산")
    for start,end in [("2014-05-01","2015-02-01"),("2015-02-01","2015-05-01"),("2016-02-01","2016-05-01")]:
        check(start+" / "+end,None,{"training_research":[dict(event_date=d, variant="research_1_5") for d in (start,end)]},"연도")
    if c in ("gyeongnam","gyeonggi"):
        check("다른 전공 인정 석사 2건", "3", {"training_research":[dict(event_date=d, variant="score_1_5") for d in ("2001-02-01","2005-02-01")]}, "학위")
    if c == "chungbuk":
        for v,y in (("term_basic",2015),("term_extended",2022),("new_school",2015),("considerate_school",2015)):
            check(f"{v} {y}",None,{"chungbuk_duty":[school_year(v,y)]},"충북")
        check("임기제 기본 선택 36개월",None,{"chungbuk_duty":[period("term_basic","2024-03-01","2027-02-28")]},"구분")
        check("같은 학교 첫해 선택 24개월",None,{"chungbuk_duty":[period("new_school","2025-03-01","2027-02-28")]},"구분")
    if c == "ulsan":
        check("학교·학급 통합 선택 1970학년도",None,{"ulsan_island_remote":[school_year("hansen",1970)]},"구분")
    if c != "jeonnam":
        continue
    p="jeonnam_professional_activity"
    for v,y in [("ga",2020),("na",2005),("da",2005),("ra",2003),("student_teacher",2000),("ah",2005),
                ("hospital",2015),("special_school",2015),("special_class",2015),("integrated_class",2015),
                ("leadership_extra",2010),("leadership_supplement",2010)]:
        code = p if v != "leadership_supplement" else "jeonnam_leadership"
        check(f"{v} {y}", "0",{code:[school_year(v,y)]},"기간")
        if y in (2003,2015):
            check(f"{v} {y} 2.28 종료", "0",{code:[school_year(v,y,True)]},"단축")
    for v,y in [("class_award",2020),("it_certificate",2020),("competition_gold",2000),("school_power",2010)]:
        check(f"{v} {y}","0",{p:[dict(variant=v,value=1,event_date=f"{y}-09-01")]},"실적")
    check("가목 종료일 통과",".0315",{p:[school_year("ga",2012)]},"일부")
    check("머목 시작일 통과",".018",{p:[period("leadership_extra","2015-09-01","2016-08-31")]},"일부")
    check("바목 2004", "0",{p:[school_year("youth",2004)]},"대조")
    check("바목 2012", ".0792",{p:[school_year("youth",2012)]},"대조")
    check("마목 2006", None,{p:[school_year("student_teacher",2006)]},"안내")
    check("러목 7번 미달", "0",{p:[dict(variant="good_lesson_extra",event_date="2026-09-01",value=1)]},"선행")
    check("자목 날짜 누락",None,{p:[dict(variant="class_award")]},"누락")
with Path(__file__).with_suffix(".csv").open("w", newline="", encoding="utf-8-sig") as output:
    writer = csv.writer(output)
    writer.writerow(["지역", "연도", "구분", "시나리오", "비교값", "서버값", "서버값-비교값"])
    writer.writerows(rows)
print(len(rows))
from django.test import Client, override_settings
from django.urls import reverse

with override_settings(ALLOWED_HOSTS=["testserver"], SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies"):
    response = Client().get(reverse("calc:guest_score_item", args=["jeonnam_professional_activity"]))
    assert response.status_code == 200
    html = response.content.decode()
    for phrase in ["실적 인정기간", "2002.3.1. ~ 2012.5.31.", "2014.7.1.", "전국과학탐구경진대회", "2016.3.1."]:
        print(phrase, phrase in html)
for row in rows:
    if row[2] in ("구분", "일부"):
        print(*row)

