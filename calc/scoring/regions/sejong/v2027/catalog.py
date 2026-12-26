"""Sejong 2027 input definitions, rate tables and category/item limits.

Besides the input fields, an item may hold data for calc/new/region_score_item.html:
``selection_guide`` (which records are counted), ``score_note`` (how the item score
is adjusted), ``rate_guide`` (tables shown under the 구분 field) and
``manual_checks`` (rules shown on screen but not calculated automatically).
"""
from decimal import Decimal
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, JOB_TRAINING_START, MANUAL_LABEL,
    RESEARCH_SCHOOL_COMBINED_CAP, RURAL_COMBINED_CAP,
    TRAINING_CREDIT_ANNUAL_CAP, TRAINING_CREDIT_RATE, TRAINING_CREDIT_TOTAL_CAP,
)


CATEGORIES = [
    {
        "code": "career",
        "name": "경력평정",
        "short_name": "경력",
        "max_score": Decimal("70"),
        "description": "학교와 기간별 경력을 가·나·다 경력으로 나누어 기록합니다.",
    },
    {
        "code": "work",
        "name": "근무성적평정",
        "short_name": "근무성적",
        "max_score": Decimal("100"),
        "description": "최근 5개 학년도 중 유리한 3개 학년도의 점수를 최근 연도 순으로 반영합니다.",
    },
    {
        "code": "training",
        "name": "연수성적평정",
        "short_name": "연수성적",
        "max_score": Decimal("30"),
        "description": "자격연수, 직무연수, 연구실적을 서로 분리하여 입력합니다.",
    },
    {
        "code": "common_bonus",
        "name": "공통가산점",
        "short_name": "공통가산점",
        "max_score": Decimal("3.5"),
        "description": "공통가산점 네 항목을 각각 입력합니다.",
    },
    {
        "code": "regional_bonus",
        "name": "세종 선택가산점",
        "short_name": "선택가산점",
        "max_score": Decimal("7.17"),
        "description": "세종 초등교사에게 적용되는 선택가산점을 기록합니다.",
    },
]


def field(label, *, required=False, help_text="", input_type="text", **extra):
    return {
        "label": label,
        "required": required,
        "help_text": help_text,
        "input_type": input_type,
        **extra,
    }


def period_fields(name="학교명"):
    return {
        "institution": field(name, required=True),
        "start_date": field("시작일", required=True, input_type="date"),
        "end_date": field("종료일", required=True, input_type="date"),
    }


def table(columns, rows, caption=""):
    """One rate table; the first cell of every row is its heading."""
    return {"caption": caption, "columns": columns, "rows": rows}


AFTER_ASSESSMENT_NOTE = "평정 기준일(2027.2.28.) 이후 기간은 점수에 반영하지 않습니다."
LEAVE_CHECK = "휴직·직위해제·정직 기간은 제외하고 입력하세요."
CAPACITY_NOTE = "교육력제고 항목(5-1, 5-2, 5-3)은 모두 합하여 최대 1.0점입니다. 넘는 점수는 5-3에서 뺍니다."


ITEMS = [
    {
        "code": "career_history",
        "category": "career",
        "name": "경력평정",
        "max_score": Decimal("70"),
        "scope": "national",
        "formula": "각 기록의 인정 월수 × 경력별 월 점수 + 남은 일수 × 경력별 일 점수. 최근 15년 기본경력(최대 64점) + 그 이전 5년 초과경력(최대 6점) = 최대 70점",
        "description": "학교·기관별 근무기간을 추가하고 해당 기간의 기본·초과 경력과 가·나·다 등급을 선택합니다.",
        "fields": {
            **period_fields("학교·기관명"),
            "variant": field(
                "경력 구분",
                required=True,
                input_type="select",
                help_text=(
                    "기본·초과: 평정기준일부터 거꾸로 최근 15년은 기본경력, 그 이전 5년은 초과경력입니다.\n"
                    "가경력: 정규 교사 경력과 인정되는 임용 전 군 경력 등.\n"
                    "나경력: 임용권자가 임용한 전임 기간제·임시교원·강사 경력.\n"
                    "다경력: 초등교사의 일반 경력에는 통상 사용하지 않으므로 교육청 확인이 있을 때만 선택하세요."
                ),
                choices=[
                    ("base_ga", "기본경력 · 가경력"),
                    ("base_na", "기본경력 · 나경력"),
                    ("base_da", "기본경력 · 다경력"),
                    ("excess_ga", "초과경력 · 가경력"),
                    ("excess_na", "초과경력 · 나경력"),
                    ("excess_da", "초과경력 · 다경력"),
                ],
            ),
        },
        "rate_guide": {
            "title": "경력 등급별 평정표",
            "subtitle": "1개월 미만은 일 단위로 계산합니다.",
            "tables": [table(["구분", "등급", "만점", "월", "일"], [
                ["기본경력 (15년)", "가", "64", "0.3555", "0.0118"],
                ["기본경력 (15년)", "나", "60", "0.3333", "0.0111"],
                ["기본경력 (15년)", "다", "56", "0.3111", "0.0103"],
                ["초과경력 (5년)", "가", "6", "0.1000", "0.0033"],
                ["초과경력 (5년)", "나", "5", "0.0833", "0.0027"],
                ["초과경력 (5년)", "다", "4", "0.0666", "0.0022"],
            ])],
            "footnotes": ["기본경력 15년, 초과경력 5년을 채우면 각각 만점", "합계는 소수점 넷째 자리에서 반올림"],
        },
        "notes": [
            "정규 교사 경력은 주로 가경력, 전임 기간제·임시교원·강사 경력은 나경력으로 구분합니다.",
            "휴직 등 별도 인정비율이 필요한 기간은 실제 인정되는 기간만 나누어 입력하세요.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "기본경력은 가·나·다 경력을 모두 합쳐 15년, 초과경력은 그 이전 5년입니다. 합계 기간이 넘지 않도록 나누어 입력하세요.",
            "같은 기간의 경력은 한 번만 입력하세요. 겹친 기간은 자동으로 제외하지 않습니다.",
            "한 달을 채우지 못하고 남은 기간이 30일이면 29일로 계산합니다. 예: 7.2.~12.31.은 5개월 29일",
            "휴직·직위해제·정직 기간은 원칙적으로 제외합니다. 육아휴직과 병역휴직은 전부, 유학휴직과 국내연수휴직은 절반만 인정합니다. 절반만 인정되는 휴직은 인정 기간만큼 종료일을 줄여 입력하세요.",
            "경력이 끊기거나 기간제 경력이 섞여 있으면 나경력을 빼고 그 이전의 가경력을 넣는 편이 유리할 수 있습니다. 다만 기본경력 15년 안에 포함한 나경력을 초과경력으로 옮길 수는 없습니다.",
            "교감 자격연수 대상자는 매 학년도 2월 말일 현재 가경력이 15년 이상이어야 합니다.",
        ],
    },
    {
        "code": "work_performance",
        "category": "work",
        "name": "근무성적평정",
        "max_score": Decimal("100"),
        "scope": "national",
        "formula": "최근 5개 학년도 중 유리한 3개 학년도를 선택한 뒤, 최근순으로 34% + 33% + 33% 반영",
        "description": "최근 5개 학년도(2022~2026학년도)의 최종 평정점(조정점)을 입력합니다. 근무성적평정점과 다면평가점을 합산한 뒤 교육청이 조정한 점수입니다. 그중 유리한 3개 학년도를 자동으로 선택합니다.",
        "selection_guide": "최근 5개 학년도 중 합산 결과가 가장 높은 3개가 선택됩니다. 초록색 ‘점수 반영’ 표시가 실제 계산에 사용된 학년도입니다.",
        "fields": {
            "year": field(
                "평정 학년도", required=True, input_type="number",
                min=ASSESSMENT_SCHOOL_YEAR - 4, max=ASSESSMENT_SCHOOL_YEAR, step=1,
            ),
            "value": field("최종 평정점(조정점)", required=True, input_type="number", min=0, max=100, step="0.001"),
        },
        "notes": [
            "확인한 최종 평정점(조정점)을 직접 입력합니다.",
            "반영 점수는 소수점 넷째 자리에서 반올림하여 셋째 자리까지 계산합니다.",
        ],
        "manual_checks": [
            "평정점이 없는 학년도는 그 앞뒤 학년도 평정점의 평균을 사용합니다. 앞이나 뒤의 점수가 없으면 그 점수를 85점으로 보고 평균을 냅니다.",
            "빠진 학년도는 자동으로 채우지 않습니다. 위 방법으로 구한 점수를 직접 입력하세요. 입력한 학년도가 3개보다 적으면 점수가 낮게 나옵니다.",
        ],
    },
    {
        "code": "training_qualification",
        "category": "training",
        "name": "자격연수성적",
        "max_score": Decimal("9"),
        "scope": "national",
        "formula": "9 - (100 - 1급 정교사 자격연수성적) × 0.025",
        "description": "1급 정교사 자격연수성적을 입력합니다. 교감 자격연수 대상자 순위명부를 기준으로 계산합니다.",
        "fields": {
            "label": field("연수명", help_text="예: 1급 정교사 자격연수"),
            "institution": field("연수기관"),
            "event_date": field("수료일", input_type="date"),
            "value": field("자격연수성적", required=True, input_type="number", min=0, max=100, step="0.01"),
        },
        "notes": [
            "만점의 80% 미만인 성적은 80점으로 계산하고, 60% 미만인 성적은 평정하지 않습니다.",
            "이전 세종 화면에 입력한 교감 자격연수 성적은 기준이 달라 이어서 계산하지 않습니다. 1급 정교사 자격연수 성적을 새로 입력해주세요.",
        ],
        "manual_checks": [
            "전문상담교사 또는 1급 정교사 자격 취득 후의 사서교사 자격연수 성적으로 대신할 수 있습니다. 하나만 입력하세요.",
            "교육대학원 등의 석사학위로 1급 정교사 자격을 취득했다면 그 성적을 사용할 수 있습니다. 이때 그 학위는 연구실적과 연수 학점에 다시 쓸 수 없습니다.",
            "자격연수 성적이 없으면 만점의 80%로 평정하므로 80점을 입력하세요.",
            "하나의 자격연수를 나누어 이수하여 성적이 둘 이상이면 평균을 계산해 입력하세요.",
            "평어로 받은 성적은 A학점 이상 90점, B학점 이상 85점, D학점 이상 80점으로 입력하세요.",
        ],
    },
    {
        "code": "training_job",
        "category": "training",
        "name": "직무연수성적",
        "max_score": Decimal("18"),
        "scope": "national",
        "formula": "최고 원점수의 환산성적 × 6 ÷ 100 + 나머지 인정 연수 횟수 × 6점(최대 2회)",
        "description": "최근 10년 이내에 수료한 60시간 이상 직무연수를 등록합니다. 성적이 가장 높은 한 건은 성적으로, 나머지 중 최대 2건은 이수실적으로 반영하므로 만점을 받으려면 3건이 필요합니다.",
        "selection_guide": "인정 가능한 연수 중 원점수가 가장 높은 1건의 환산점수가 자동 반영됩니다. 나머지 중 최대 2건에는 이수실적 각 6점이 반영됩니다. 초록색 기록이 최고 성적으로 선택된 연수이며 이수실적에는 다시 쓰지 않습니다.",
        "fields": {
            "label": field("연수명", required=True),
            "institution": field("연수기관"),
            "event_date": field(
                "수료일",
                required=True,
                input_type="date",
                min=JOB_TRAINING_START.isoformat(),
                max=ASSESSMENT_DATE.isoformat(),
                help_text="2027년 평정 기준 인정 기간: 2017.3.1. ~ 2027.2.28.",
            ),
            "value": field(
                "연수성적", required=True, input_type="number", min=0, max=100, step="0.01",
                help_text="환산성적: 95점 초과 100점, 90점 초과 95점, 85점 초과 90점, 85점 이하 85점, 80점 미만 80점",
            ),
            "extra_value": field(
                "이수시간",
                required=True,
                input_type="number",
                min=60,
                max=1000,
                step=1,
                help_text="60시간 이상 직무연수만 인정됩니다.",
            ),
        },
        "notes": [
            "해당 직위에서 최근 10년 이내에 수료한 60시간 이상의 직무연수만 인정됩니다. 10년 2개월까지 인정하던 특례는 2026.4.1. 이후 명부부터 적용하지 않습니다.",
            "만점의 60% 미만인 성적은 평정하지 않습니다.",
            "120시간이나 180시간 이상의 연수도 1회로 봅니다.",
            "한국사 자격요건에 사용한 연수라도 자동으로 가져오지 않으며 이 화면에서 별도로 입력합니다.",
        ],
        "manual_checks": [
            "같은 직무연수를 이 항목과 공통가산점의 연수 학점에 함께 쓸 수 없습니다. 유리한 한쪽에만 입력하세요.",
            "같거나 비슷한 과정은 하나만 인정합니다. 과목의 70% 이상이 다르다는 것을 증명할 수 있을 때만 둘 다 입력하세요.",
            "2013.12.31.까지 개설된 연수는 기간이 겹치면 하나만 인정될 수 있습니다.",
            "평어로 받은 성적은 최상위 등급 90점, 그다음 등급 85점으로 입력하세요. 셋째 등급 이하는 환산성적이 80점이므로 79점으로 입력하면 맞게 계산됩니다.",
        ],
    },
    {
        "code": "training_research",
        "category": "training",
        "name": "연구실적",
        "max_score": Decimal("3"),
        "scope": "national",
        "formula": "연구대회 연도별 최고 1건 + 학위 1개, 합계 최대 3점",
        "description": "연구대회 입상실적과 학위취득실적을 각각 등록합니다.",
        "selection_guide": "연구대회는 학년도별로 점수가 가장 높은 1건, 학위는 하나만 반영합니다. 반영하지 않은 기록에는 이유를 표시합니다.",
        "fields": {
            "label": field("실적명", required=True),
            "institution": field("주관기관·대학"),
            "event_date": field("취득·입상일", input_type="date", help_text="연구대회는 입상일을 꼭 입력하세요. 학년도별로 1건만 반영합니다."),
            "variant": field(
                "실적 구분",
                required=True,
                input_type="select",
                help_text="아래 점수표에서 연구대회 규모·등급·공동연구 인원 또는 학위 구분에 해당하는 점수를 확인해 선택하세요.",
                choices=[
                    ("score_3", "직무 관련 박사학위 · 3점"),
                    ("score_1_5", "직무 관련 석사 또는 그 밖의 박사 · 1.5점"),
                    ("score_1", "그 밖의 석사 · 1점"),
                    ("early_master_1_5", "직무 관련 석사(2005년 1학기까지 입학) · 1.5점"),
                    ("early_master_1", "그 밖의 석사(2005년 1학기까지 입학) · 1점"),
                    ("research_1_5", "연구대회 입상 · 1.500점"),
                    ("research_1_25", "연구대회 입상 · 1.250점"),
                    ("research_1_05", "연구대회 입상 · 1.050점"),
                    ("research_1", "연구대회 입상 · 1.000점"),
                    ("research_0_875", "연구대회 입상 · 0.875점"),
                    ("research_0_75", "연구대회 입상 · 0.750점"),
                    ("research_0_7", "연구대회 입상 · 0.700점"),
                    ("research_0_625", "연구대회 입상 · 0.625점"),
                    ("research_0_525", "연구대회 입상 · 0.525점"),
                    ("research_0_5", "연구대회 입상 · 0.500점"),
                    ("research_0_45", "연구대회 입상 · 0.450점"),
                    ("research_0_375", "연구대회 입상 · 0.375점"),
                    ("research_0_35", "연구대회 입상 · 0.350점"),
                    ("research_0_3", "연구대회 입상 · 0.300점"),
                    ("research_0_25", "연구대회 입상 · 0.250점"),
                    ("research_0_225", "연구대회 입상 · 0.225점"),
                    ("research_0_15", "연구대회 입상 · 0.150점"),
                ],
            ),
        },
        "rate_guide": {
            "title": "연구대회 입상실적 평정표",
            "subtitle": "등급과 연구자 수를 함께 확인하세요.",
            "tables": [
                table(["등급", "1인", "2인", "3인", "4인 이상"], [
                    ["1등급", "1.500", "1.050", "0.750", "0.450"],
                    ["2등급", "1.250", "0.875", "0.625", "0.375"],
                    ["3등급", "1.000", "0.700", "0.500", "0.300"],
                ], "전국 규모 연구대회"),
                table(["등급", "1인", "2인", "3인", "4인 이상"], [
                    ["1등급", "1.000", "0.700", "0.500", "0.300"],
                    ["2등급", "0.750", "0.525", "0.375", "0.225"],
                    ["3등급", "0.500", "0.350", "0.250", "0.150"],
                ], "시·도 규모 연구대회"),
            ],
            "footnotes": [
                "박사: 직무 관련 3점 / 그 밖의 학위 1.5점",
                "석사: 직무 관련 1.5점 / 그 밖의 학위 1점",
                "2005년 1학기까지 입학한 석사는 2개까지 합산",
            ],
        },
        "notes": [
            "연구대회 입상실적은 1년에 1회만 인정하므로 같은 학년도에는 가장 높은 점수의 1건만 반영합니다.",
            "2015년까지는 1월부터 12월까지, 2016학년도는 2016.1.1.~2017.2.28., 그 뒤에는 3월부터 다음 해 2월까지를 1년으로 봅니다.",
            "입상일은 상장에 적힌 날짜를 입력하세요.",
        ],
        "manual_checks": [
            "교원으로 임용되기 전에 취득한 학위는 인정하지 않습니다.",
            "공동작은 1997.7.9. 이전 입상실적이면 인원과 관계없이 1인작 점수를 선택하세요.",
            "자격연수 성적으로 이미 평정한 석사학위는 입력하지 마세요.",
            "석사학위 2개를 합산하려면 두 학위 모두 2005년 1학기까지 입학한 과정이어야 하며 전공이 서로 달라야 합니다.",
        ],
    },
    {
        "code": "common_research_school",
        "category": "common_bonus",
        "name": "연구학교 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "월 0.018점 + 일 0.0006점(최대 1점). 선택가산점 1번과 합하여 최대 1점",
        "description": "교육부 지정 연구·시범·실험학교에서 유공교원으로 근무한 기간을 기록합니다.",
        "fields": period_fields("연구학교명"),
        "notes": ["다른 시·도에서 얻은 실적도 모두 인정합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요. 선택가산점 1번의 시·도 지정 연구학교와 겹치는 기간도 같습니다.",
            f"{LEAVE_CHECK} 1개월 이상 이어진 연가·병가·특별휴가 기간도 제외합니다.",
            "순회교사로 근무한 기간은 연구학교 가산점 대상이 아닙니다.",
        ],
    },
    {
        "code": "common_foreign_institution",
        "category": "common_bonus",
        "name": "재외국민교육기관 파견 근무경력",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "월 0.015점 + 일 0.0005점(최대 0.5점)",
        "description": "재외국민교육기관 파견 근무기간을 기관별로 기록합니다.",
        "fields": period_fields("기관명"),
        "notes": [AFTER_ASSESSMENT_NOTE],
    },
    {
        "code": "common_training_credit",
        "category": "common_bonus",
        "name": "연수이수 학점 실적",
        "max_score": TRAINING_CREDIT_TOTAL_CAP,
        "scope": "regional",
        "formula": f"15시간당 1학점, 1학점당 {TRAINING_CREDIT_RATE}점. 학년도별 최대 {TRAINING_CREDIT_ANNUAL_CAP}점(4학점), 전체 최대 {TRAINING_CREDIT_TOTAL_CAP}점",
        "description": "학점화 대상 직무연수의 인정 학점을 학년도별로 입력합니다.",
        "selection_guide": f"학년도별 {TRAINING_CREDIT_ANNUAL_CAP}점과 전체 {TRAINING_CREDIT_TOTAL_CAP}점 상한 안에서 실제 반영되는 연수를 초록색으로 표시합니다.",
        "fields": {
            "label": field("연수명", required=True),
            "institution": field("연수기관"),
            "year": field("인정 학년도", required=True, input_type="number", min=1998, max=ASSESSMENT_SCHOOL_YEAR, step=1),
            "value": field(
                "인정 학점",
                required=True,
                input_type="number",
                min=0,
                max=100,
                step="0.1",
                help_text="15시간당 1학점으로 계산합니다.",
            ),
        },
        "notes": ["임용 후에 이수한 직무연수만 인정합니다."],
        "manual_checks": [
            "직무연수성적에 사용한 연수는 여기에 다시 입력할 수 없습니다.",
            "한 학년도의 연수시간을 모두 더해 15시간마다 1학점으로 바꾸고, 남는 시간은 버립니다.",
            "2015년까지는 1월부터 12월까지, 2016학년도는 2016.1.1.~2017.2.28., 그 뒤에는 3월부터 다음 해 2월까지를 한 학년도로 봅니다.",
            "학위와 국가기술자격 취득으로 인정받은 학점도 입력할 수 있습니다. 연수성적에 사용한 학위는 제외하세요.",
            "교육역량강화 연수로 선택가산점 5-1번에 입력한 연수는 제외하세요.",
            "2013.12.31.까지 개설된 연수는 기간이 겹치면 하나만 인정될 수 있습니다.",
        ],
    },
    {
        "code": "common_school_violence",
        "category": "common_bonus",
        "name": "학교폭력 예방 및 해결 기여 실적",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "학년도별 0.1점(최대 1점)",
        "description": "학교폭력 예방 및 해결에 기여한 교원으로 인정받은 학년도를 기록합니다.",
        "fields": {
            "institution": field("학교명", required=True),
            "year": field("학년도", required=True, input_type="number", min=2013, max=ASSESSMENT_SCHOOL_YEAR, step=1),
        },
        "notes": ["1년에 0.1점만 인정합니다. 2013.1.1. 이후 선정된 학년도만 입력하세요."],
    },
    {
        "code": "sejong_designated_research",
        "category": "regional_bonus",
        "name": "1. 시·도 지정 연구학교·교육실습 협력학교 근무경력",
        "max_score": RESEARCH_SCHOOL_COMBINED_CAP,
        "scope": "regional",
        "formula": "구분별 월·일 점수 합계. 공통가산점 연구학교와 합하여 최대 1점",
        "score_note": "현재 점수는 공통가산점의 연구학교 근무경력과 합산한 1.0점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "시·도교육청 지정 연구학교, 교육실습 대용학교, 교육실습 협력학교의 유공교원으로 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[
                    ("designated", "시·도 지정 연구·시범·실험학교"),
                    ("practice_sejong", "교육실습 대용학교 (세종)"),
                    ("practice_other", "교육실습 대용학교 (다른 시·도)"),
                    ("practice_partner", "교육실습 협력학교"),
                ],
            ),
        },
        "rate_guide": {
            "title": "연구학교·교육실습학교 평정표",
            "subtitle": "구분과 근무기간에 따른 월·일 평정점입니다.",
            "tables": [table(["구분", "인정 기간", "월", "일"], [
                ["시·도 지정 연구학교", "2013.1.1.부터", "0.010", "0.00033"],
                ["교육실습 대용학교 (세종)", "2013.1.1. ~ 2017.2.28.", "0.010", "0.00033"],
                ["교육실습 대용학교 (다른 시·도)", "2013.1.1. ~ 2015.12.31.", "0.010", "0.00033"],
                ["교육실습 협력학교", "2013.1.1. ~ 2015.12.31.", "0.005", "0.00017"],
            ])],
            "footnotes": ["공통가산점 연구학교와 합산 상한 1.0점"],
        },
        "notes": ["다른 시·도에서 근무한 경력도 인정합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "유공교원으로 인정받은 기간만 입력하세요.",
            "연구학교와 교육실습학교 경력이 서로 겹치면 유리한 하나만 입력하세요. 공통가산점의 교육부 지정 연구학교와 겹치는 기간도 같습니다.",
            f"{LEAVE_CHECK} 1개월 이상 이어진 연가·병가·특별휴가 기간도 제외합니다.",
        ],
    },
    {
        "code": "sejong_leadership",
        "category": "regional_bonus",
        "name": "2. 보직교사·교육전문직원 근무경력",
        "max_score": Decimal("1.67"),
        "scope": "regional",
        "formula": "처음 5년 월 0.021점(최대 1.25점) + 5년 초과분 월 0.007점(5년까지, 최대 0.42점) = 최대 1.67점",
        "score_note": "현재 점수는 모든 기록의 기간을 더해 처음 5년은 기본경력, 그다음 5년은 초과경력으로 계산한 값입니다. 그래서 기록점수를 그대로 더한 값과 다를 수 있습니다.",
        "description": "1급 정교사 자격을 취득한 뒤 보직교사로 근무한 기간과 교육전문직원으로 근무한 기간을 기록합니다.",
        "fields": period_fields("학교·기관명"),
        "rate_guide": {
            "title": "보직교사·교육전문직원 평정표",
            "subtitle": "두 경력을 합하여 5년까지 기본경력, 그다음 5년은 초과경력입니다.",
            "tables": [table(["구분", "상한", "월", "일"], [
                ["기본경력 (5년)", "1.25", "0.021", "0.0007"],
                ["초과경력 (5년)", "0.42", "0.007", "0.0002"],
            ])],
            "footnotes": ["2013.1.1. 이후 경력만 인정"],
        },
        "notes": ["다른 시·도에서 근무한 경력도 인정합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "1급 정교사 자격을 취득한 뒤의 경력만 입력하세요.",
            "보직교사 직무대리 경력과 학교장이 임의로 부여한 보직교사 경력은 인정하지 않습니다.",
            "교육전문직원은 5급 상당 이하로 근무한 경력만 입력하세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "sejong_island_remote",
        "category": "regional_bonus",
        "name": "3. 도서·벽지 근무경력",
        "max_score": Decimal("2"),
        "scope": "regional",
        "formula": "급지별 월·일 점수 합계(최대 2점). 다른 시·도 경력은 최대 1.4점",
        "description": "도서·벽지 학교의 근무기간과 급지를 기록합니다. 세종과 다른 시·도의 배점이 다릅니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "지역과 급지",
                required=True,
                input_type="select",
                choices=[
                    ("sejong_ga", "세종 · 가급지"), ("sejong_na", "세종 · 나급지"),
                    ("sejong_da", "세종 · 다급지"), ("sejong_ra", "세종 · 라급지"),
                    ("other_ga", "다른 시·도 · 가급지"), ("other_na", "다른 시·도 · 나급지"),
                    ("other_da", "다른 시·도 · 다급지"), ("other_ra", "다른 시·도 · 라급지"),
                ],
            ),
        },
        "rate_guide": {
            "title": "도서·벽지 급지별 평정표",
            "subtitle": "세종은 기본점수에 부가가산점을 더한 값입니다.",
            "tables": [
                table(["급지", "월", "일"], [
                    ["가", "0.125", "0.00416"], ["나", "0.096", "0.00319"],
                    ["다", "0.067", "0.00223"], ["라", "0.038", "0.00126"],
                ], "세종 (2013.1.1. ~ 2018.2.28.)"),
                table(["급지", "월", "일"], [
                    ["가", "0.042", "0.00140"], ["나", "0.034", "0.00113"],
                    ["다", "0.025", "0.00083"], ["라", "0.017", "0.00056"],
                ], "다른 시·도 (2013.1.1. ~ 2015.12.31.)"),
            ],
            "footnotes": ["다른 시·도 경력은 1.4점까지", "농어촌·지역사회학교와 합산 상한 3.5점"],
        },
        "notes": ["급지는 근무 당시의 도서·벽지 지정 내용을 확인하세요."],
        "manual_checks": [
            "쌍류초는 2015.3.1.자까지 발령받은 교원이 2018.2.28.까지 실제 근무한 기간만 인정합니다. 2015.3.2. 이후 발령받았다면 4번 농어촌학교에 입력하세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "sejong_rural",
        "category": "regional_bonus",
        "name": "4. 농어촌학교·지역사회학교 근무경력",
        "max_score": RURAL_COMBINED_CAP,
        "scope": "regional",
        "formula": "급지별 월·일 점수 합계. 도서·벽지 근무경력과 합하여 최대 3.5점",
        "score_note": "현재 점수는 도서·벽지 근무경력과 합산한 3.5점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "세종시 학교의 근무기간과 급지를 기록합니다. 가·나·다급지가 아닌 세종시 초등학교는 모두 라급지입니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "급지",
                required=True,
                input_type="select",
                help_text="아래 급지별 학교 표에서 근무한 시기의 급지를 확인하세요. 라급지의 시기별 배점은 자동으로 나누어 계산합니다.",
                choices=[
                    ("grade_ga", "가급지"), ("grade_na", "나급지"), ("grade_da", "다급지"),
                    ("grade_ra", "라급지 · 지역사회학교"),
                ],
            ),
        },
        "rate_guide": {
            "title": "농어촌·지역사회학교 평정표",
            "subtitle": "2013.1.1. 이후 세종시 학교의 근무경력만 인정합니다.",
            "tables": [
                table(["급지", "근무기간", "월", "일"], [
                    ["가", "2013.1.1.부터", "0.020", "0.00067"],
                    ["나", "2013.1.1.부터", "0.018", "0.00060"],
                    ["다", "2013.1.1.부터", "0.016", "0.00053"],
                    ["라", "2021.2.28.까지", "0.014", "0.00047"],
                    ["라", "2021.3.1. ~ 2023.2.28.", "0.010", "0.00033"],
                    ["라", "2023.3.1.부터", "0.012", "0.00040"],
                ]),
                table(["급지", "초등학교"], [
                    ["가", "쌍류초, 소정초, 의랑초, 전의초, 전동초, 수왕초(2022.2.28.까지)"],
                    ["나", "연동초, 연서초, 연봉초, 연남초, 장기초, 부강초, 감성초, 금남초(2021.2.28.까지), 수왕초(2022.3.1.부터)"],
                    ["다", "조치원대동초, 조치원명동초, 조치원교동초, 조치원신봉초, 세종도원초, 금남초(2021.3.1.부터)"],
                    ["라", "그 밖의 모든 초등학교"],
                ], "급지별 학교"),
            ],
            "footnotes": ["도서·벽지 근무경력과 합산 상한 3.5점"],
        },
        "notes": ["다른 시·도의 농어촌학교 경력은 인정하지 않습니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "2021.3.1. 이후 근무를 유예한 기간은 학교 급지와 관계없이 라급지로 나누어 입력하세요.",
            "2020.2.29.까지 금남초에 전입하여 계속 근무 중이면 나급지, 2022.2.28.까지 수왕초에 전입하여 계속 근무 중이면 가급지로 입력하세요.",
            "파견교사, 교육청 소속 순회교사(특수, 전문상담), 늘봄지원팀장은 라급지로 입력하세요.",
            "쌍류초는 2015.3.2. 이후 발령받은 교원부터 여기에 입력합니다.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "sejong_capacity_training",
        "category": "regional_bonus",
        "name": "5-1. 교육력제고 · 교육역량강화 연수",
        "max_score": Decimal("0.24"),
        "scope": "regional",
        "formula": "학점당 원격연수 0.01점, 집합연수 0.02점. 각각 1년 최대 0.04점, 전체 최대 0.24점",
        "description": "2013.1.1.부터 2015.12.31.까지 이수한 교육역량강화 연수를 과정별로 기록합니다.",
        "fields": {
            "label": field("연수명", required=True),
            "institution": field("연수기관"),
            "year": field("이수 연도", required=True, input_type="number", min=2013, max=2015, step=1),
            "variant": field(
                "연수 구분",
                required=True,
                input_type="select",
                choices=[("online", "원격연수 · 학점당 0.01점"), ("offline", "집합연수 · 학점당 0.02점")],
            ),
            "value": field(
                "인정 학점", required=True, input_type="number", min=0, max=100, step=1,
                help_text="과정마다 15시간당 1학점으로 계산하고 남는 시간은 버립니다.",
            ),
        },
        "notes": [
            "연도는 1월 1일부터 12월 31일까지로 구분합니다.",
            "2031.3.31.자 명부 작성부터 폐지되는 가산점입니다.",
            CAPACITY_NOTE,
        ],
        "manual_checks": [
            "두 개 이상의 연수시간을 더하여 1학점으로 만들 수 없습니다. 과정마다 따로 입력하세요.",
            "직무연수성적이나 공통가산점의 연수 학점에 사용한 연수는 다시 입력할 수 없습니다.",
            "다른 시·도에서 얻은 교육역량강화 연수 가산점은 인정하지 않습니다.",
        ],
    },
    {
        "code": "sejong_neulbeot",
        "category": "regional_bonus",
        "name": "5-2. 교육력제고 · 세종늘벗학교 근무실적",
        "max_score": Decimal("0.3"),
        "scope": "regional",
        "formula": "월 0.005점 + 일 0.00017점(최대 0.3점)",
        "description": "세종늘벗학교(종전 Wee스쿨)에서 근무한 기간을 기록합니다. 파견교사도 포함합니다.",
        "fields": period_fields("기관명"),
        "notes": ["2022.3.1. 이후 경력만 인정합니다.", CAPACITY_NOTE, AFTER_ASSESSMENT_NOTE],
        "manual_checks": [LEAVE_CHECK],
    },
    {
        "code": "sejong_practice_contest",
        "category": "regional_bonus",
        "name": "5-3. 교육력제고 · 특성화 실천사례대회",
        "max_score": Decimal("0.75"),
        "scope": "regional",
        "formula": "1등급 0.3점, 2등급 0.25점, 3등급 0.2점(최대 0.75점)",
        "score_note": "현재 점수는 교육력제고 항목(5-1, 5-2, 5-3)을 모두 합한 1.0점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "교육감 인정 특성화 실천사례대회의 입상실적을 기록합니다. 2013.1.1.부터 2021.2.28.까지의 실적만 인정합니다.",
        "selection_guide": "같은 학년도의 입상실적은 점수가 가장 높은 1건만 반영합니다. 반영하지 않은 기록에는 이유를 표시합니다.",
        "fields": {
            "label": field("대회명·분야", required=True),
            "event_date": field("입상일", required=True, input_type="date", min="2013-01-01", max="2021-02-28"),
            "variant": field(
                "입상 등급",
                required=True,
                input_type="select",
                choices=[("grade_1", "1등급 · 0.3점"), ("grade_2", "2등급 · 0.25점"), ("grade_3", "3등급 · 0.2점")],
            ),
        },
        "notes": [
            "인정 분야: 배움중심수업, 생활지도, 진학지도, 진로지도, 융합탐구(종전 영재지도 포함), 기능지도, 체육지도, 올리사랑(2015.2.28.까지)",
        ],
        "manual_checks": [
            "두 명 이상이 함께 만든 작품은 인정하지 않습니다.",
            "다른 시·도에서 얻은 실적은 인정하지 않습니다.",
        ],
    },
]

ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
CATEGORY_BY_CODE = {category["code"]: category for category in CATEGORIES}
for item in ITEMS:
    item.update(rule_region="sejong", rule_year=CURRENT_RULE_YEAR, manual_label=MANUAL_LABEL)
    if "rate_guide" in item:
        item["rate_guide"]["after"] = "variant" if "variant" in item["fields"] else "end_date"
for category in CATEGORIES:
    category["items"] = [item for item in ITEMS if item["category"] == category["code"]]
