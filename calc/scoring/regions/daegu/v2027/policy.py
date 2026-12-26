"""대구광역시 2027 local policy, checked against the 2027 승진후보자 명부 작성 요령(초등).

Rates and limits for one item live next to its calculation; values shared by the
calculation and the input screen live here. No other region imports this file.
"""
from datetime import date
from decimal import Decimal

CURRENT_RULE_YEAR = 2027
ASSESSMENT_DATE = date(2027, 2, 28)
ASSESSMENT_SCHOOL_YEAR = 2026
JOB_TRAINING_START = date(2017, 3, 1)
TRAINING_CREDIT_RATE = Decimal("0.02")
TRAINING_CREDIT_ANNUAL_CAP = Decimal("0.08")
TRAINING_CREDIT_TOTAL_CAP = Decimal("1")
# 공통가산점 연구학교와 교육감 지정 연구학교·교육실습학교를 합한 상한
RESEARCH_SCHOOL_COMBINED_CAP = Decimal("1.7")
# 농어촌교육진흥지역과 교육특구 근무경력을 합한 상한
RURAL_ZONE_COMBINED_CAP = Decimal("1.7")
# 별정 경력과 실적을 모두 합한 상한
SPECIAL_CAREER_COMBINED_CAP = Decimal("1.55")
MANUAL_LABEL = "2027 대구 승진후보자 명부 작성 요령 기준"
