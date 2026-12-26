"""부산광역시 2027 local policy, checked against the 2026학년도 교육공무원 승진규정에 따른 사무처리 요령(유·초등).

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
# 2004.2.29.까지 이수한 직무연수 학점의 연도별 상한
FORMER_TRAINING_CREDIT_ANNUAL_CAP = Decimal("0.12")
FORMER_TRAINING_CREDIT_LAST_YEAR = 2003
# 공통가산점 연구학교와 교육감 지정 연구학교 등을 모두 합한 상한
RESEARCH_SCHOOL_COMBINED_CAP = Decimal("1.5")
MANUAL_LABEL = "2027.2.28. 기준 부산 승진규정 사무처리 요령"
