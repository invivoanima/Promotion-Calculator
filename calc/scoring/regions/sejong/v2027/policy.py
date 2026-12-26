"""세종특별자치시 2027 local policy, checked against the 2027학년도 인사업무 처리요령.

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
# 선택가산점은 2013.1.1. 이후 실적만 인정
REGIONAL_BONUS_START = date(2013, 1, 1)
# 공통가산점 1번과 선택가산점 1번을 합한 상한
RESEARCH_SCHOOL_COMBINED_CAP = Decimal("1")
# 선택가산점 3번 도서·벽지와 4번 농어촌·지역사회학교를 합한 상한
RURAL_COMBINED_CAP = Decimal("3.5")
# 선택가산점 5번 교육력제고 항목을 모두 합한 상한
EDUCATION_CAPACITY_COMBINED_CAP = Decimal("1")
MANUAL_LABEL = "2027학년도 세종 인사업무 처리요령 기준"
