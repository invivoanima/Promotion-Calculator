"""충청북도 2027 local policy, checked against the 충청북도교육청 초등교육공무원 승진가산점 평정 규정(2026. 8. 20. 일부개정).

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
# 공통가산점 연구학교와 교육감 지정 연구학교·교육실습협력학교를 합한 상한
RESEARCH_SCHOOL_COMBINED_CAP = Decimal("1.25")
# 도서·벽지, 농촌교육진흥학교, 지역사회학교 근무경력을 합한 상한
SCHOOL_LOCATION_COMBINED_CAP = Decimal("2")
# 전담 근무경력 상한. 보직교사·교육전문직원 초과 경력도 포함
DUTY_COMBINED_CAP = Decimal("1.2")
# 청소년단체, 교과서 집필, 유공 교사 실적을 합한 상한
EDUCATION_COMBINED_CAP = Decimal("1.5")
MANUAL_LABEL = "충북 초등교육공무원 승진가산점 평정 규정(2026.8.20. 개정) 기준"
