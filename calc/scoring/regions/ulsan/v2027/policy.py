"""울산광역시 2027 local policy, checked against the 2027년도 초등 교육공무원승진규정에 따른 사무처리요령.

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
# 재외국민교육기관 파견과 파견교원 근무경력을 합한 상한
DISPATCH_COMBINED_CAP = Decimal("1")
# 특수여건학교 상한. 2021.3.1. 이후 전입자는 도서·벽지까지 합하여 적용
SPECIAL_CONDITION_CAP = Decimal("1.26")
# 청소년단체, 학습지도연구대회, 교육활동 우수지도실적을 합한 상한
EDUCATION_COMBINED_CAP = Decimal("0.3")
MANUAL_LABEL = "2027년도 울산 승진규정 사무처리요령 기준"
