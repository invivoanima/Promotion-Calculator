"""강원특별자치도 2027 local policy, checked against the 2026 교육공무원 인사실무편람.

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
# 도서·벽지와 농어촌학교 근무경력을 합한 상한
SCHOOL_LOCATION_COMBINED_CAP = Decimal("3.5")
MANUAL_LABEL = "2026 강원 교육공무원 인사실무편람 기준"
