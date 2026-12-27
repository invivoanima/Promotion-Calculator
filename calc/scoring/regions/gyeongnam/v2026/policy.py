"""경상남도 local policy. Statutory baseline; training periods, credit limits and award years follow the 2026 local manual.

Confirm the education-office manual before changing VERIFICATION_STATUS in __init__.py.
No other region imports this file.
"""
from datetime import date
from decimal import Decimal

ASSESSMENT_DATE = date(2026, 2, 28)
# Supplementary article 3 of the promotion rule: 10 years 2 months through the 2025 school year.
JOB_TRAINING_START = date(2016, 1, 1)
TRAINING_CREDIT_RATE = Decimal("0.02")
TRAINING_CREDIT_ANNUAL_CAP = Decimal("0.08")  # 2026 Gyeongnam manual pp. 4, 24 and 135.
TRAINING_CREDIT_TOTAL_CAP = Decimal("1")
RULE_NOTICE = "교육청 원문 대조 전 기본 계산입니다. 직무연수 인정기간, 연수 학점 상한(학년도별 0.08점·총 1점), 연구대회의 연도 구분은 경상남도교육청 2026년 처리요령을 따릅니다. 그 밖의 지역 기준은 확인이 필요하며 선택가산점은 총점에서 제외합니다."
SOURCE_LINKS = [{"title": "교육공무원 승진규정 (2026.2.28. 기준 적용 법령)", "url": 'https://law.go.kr/LSW/lsPdfPrint.do?ancYnChk=0&bylChaChk=N&efGubun=Y&efYd=20230613&joAllCheck=Y&joEfOutPutYn=on&lsiSeq=251543&mokChaChk=N'}]
