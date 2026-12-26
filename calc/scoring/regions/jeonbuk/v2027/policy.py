"""전북특별자치도 2027 local policy, checked against the 2027 유·초등 교육공무원 인사업무처리요령.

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
# 공통가산점 연구학교와 교육감 지정 연구학교를 합한 상한
RESEARCH_SCHOOL_COMBINED_CAP = Decimal("1")
# 보직교사와 공통가산점 학교폭력 예방 실적을 합한 상한
HEAD_TEACHER_COMBINED_CAP = Decimal("2")
# 도서·벽지, 농어촌학교, 그 밖의 공립학교 근무경력을 합한 상한
SCHOOL_LOCATION_COMBINED_CAP = Decimal("3")
# 교육실습협력학교와 청소년단체 지도실적을 합한 상한
STUDENT_GUIDANCE_COMBINED_CAP = Decimal("0.2")
MANUAL_LABEL = "2027 전북 유·초등 교육공무원 인사업무처리요령 기준"
