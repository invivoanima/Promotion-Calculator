"""Jeonbuk 2027 input definitions, rate tables and category/item limits.

Besides the input fields, an item may hold data for calc/new/region_score_item.html:
``selection_guide`` (which records are counted), ``score_note`` (how the item score
is adjusted), ``rate_guide`` (tables shown under the 구분 field) and
``manual_checks`` (rules shown on screen but not calculated automatically).
"""
from decimal import Decimal
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, JOB_TRAINING_START, MANUAL_LABEL,
    HEAD_TEACHER_COMBINED_CAP, RESEARCH_SCHOOL_COMBINED_CAP, SCHOOL_LOCATION_COMBINED_CAP, STUDENT_GUIDANCE_COMBINED_CAP,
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
        "name": "전북 선택가산점",
        "short_name": "선택가산점",
        "max_score": Decimal("8.34"),
        "description": "전북 초등교사에게 적용되는 선택가산점을 기록합니다.",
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
MERIT_CHECK = "교육청의 유공교원 명부에 등재된 경력만 입력하세요."
ABSENCE_CHECK = "휴직·직위해제·정직 기간은 제외하세요. 2014.3.1.부터는 파견 기간과 이어서 30일 이상 쉰 휴가 기간도 제외합니다."
SCHOOL_ABSENCE_CHECK = "휴직·직위해제·정직 기간은 제외하세요. 2014.3.1.부터는 파견 기간과 이어서 30일 이상 쉰 휴가 기간도 제외합니다. 다만 공무상 병가와 출산휴가 기간은 인정합니다."
LOCATION_SCORE_NOTE = "현재 점수는 도서·벽지, 농어촌학교, 그 밖의 공립학교 경력을 모두 합한 3점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다."
GUIDANCE_SCORE_NOTE = "현재 점수는 교육실습협력학교와 청소년단체 실적을 합한 0.2점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다."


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
            "휴직·직위해제·정직 기간은 원칙적으로 제외합니다. 육아휴직·입양휴직·병역휴직·공무상 질병휴직·노조 전임자 휴직은 전부, 유학휴직·국내연수휴직·비상근 고용휴직은 절반만 인정합니다. 절반만 인정되는 휴직은 인정 기간만큼 종료일을 줄여 입력하세요.",
            "경력이 끊기거나 기간제 경력이 섞여 있으면 나경력을 빼고 그 이전의 가경력을 넣는 편이 유리할 수 있습니다. 다만 기본경력 15년 안에 포함한 나경력을 초과경력으로 옮길 수는 없습니다.",
            "임용 전 군 복무기간은 의무복무로 실제 복무한 기간만 3년까지 가경력으로 인정합니다.",
        ],
    },
    {
        "code": "work_performance",
        "category": "work",
        "name": "근무성적평정",
        "max_score": Decimal("100"),
        "scope": "national",
        "formula": "최근 5개 학년도 중 유리한 3개 학년도를 선택한 뒤, 최근순으로 34% + 33% + 33% 반영",
        "description": "최근 5개 학년도(2022~2026학년도)의 합산점을 입력합니다. 근무성적평정점과 다면평가점을 합한 점수입니다. 그중 유리한 3개 학년도를 자동으로 선택합니다.",
        "selection_guide": "최근 5개 학년도 중 합산 결과가 가장 높은 3개가 선택됩니다. 초록색 ‘점수 반영’ 표시가 실제 계산에 사용된 학년도입니다.",
        "fields": {
            "year": field(
                "평정 학년도", required=True, input_type="number",
                min=ASSESSMENT_SCHOOL_YEAR - 4, max=ASSESSMENT_SCHOOL_YEAR, step=1,
            ),
            "value": field("합산점", required=True, input_type="number", min=0, max=100, step="0.001"),
        },
        "notes": [
            "확인한 합산점을 직접 입력합니다.",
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
            "이전 전북 화면에 입력한 교감 자격연수 성적은 기준이 달라 이어서 계산하지 않습니다. 1급 정교사 자격연수 성적을 새로 입력해주세요.",
        ],
        "manual_checks": [
            "전문상담교사 또는 1급 정교사 자격 취득 후의 사서교사 자격연수 성적으로 대신할 수 있습니다. 하나만 입력하세요.",
            "교육대학원 등의 석사학위나 방송통신대학교 초등교육과 졸업으로 1급 정교사 자격을 취득했다면 그 성적을 사용할 수 있습니다. 이때 그 학위는 연구실적에 다시 쓸 수 없습니다. 1급 정교사 자격을 취득한 뒤에 받은 석사학위 성적으로는 대신할 수 없습니다.",
            "자격연수 성적이 없으면 만점의 80%로 평정하므로 80점을 입력하세요.",
            "하나의 자격연수를 나누어 이수하여 성적이 둘 이상이면 평균을 계산해 입력하세요.",
            "학점으로 받은 성적은 A학점 이상 90점, B학점 이상 85점, D학점 이상 80점으로 입력하세요.",
        ],
    },
    {
        "code": "training_job",
        "category": "training",
        "name": "직무연수성적",
        "max_score": Decimal("18"),
        "scope": "national",
        "formula": "최고 원점수의 환산성적 × 6 ÷ 100 + 나머지 인정 연수 횟수 × 6점(최대 2회)",
        "description": "최근 10년 이내에 수료한 60시간 이상 직무연수를 등록합니다. 성적이 가장 높은 한 건은 성적으로, 나머지 중 최대 2건은 이수실적으로 반영합니다. 한 학년도에 1건만 평정하므로 만점을 받으려면 서로 다른 학년도의 연수 3건이 필요합니다.",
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
            "해당 직위에서 최근 10년 이내에 수료한 60시간 이상의 직무연수만 인정됩니다.",
            "한 학년도에 1건만 평정합니다. 2016학년도는 2016.1.1.~2017.2.28., 그 뒤에는 3월부터 다음 해 2월까지를 한 학년도로 봅니다.",
            "만점의 60% 미만인 성적은 평정하지 않습니다.",
            "120시간이나 180시간 이상의 연수도 1회로 봅니다.",
            "한국사 자격요건에 사용한 연수라도 자동으로 가져오지 않으며 이 화면에서 별도로 입력합니다.",
        ],
        "manual_checks": [
            "공통가산점의 연수 학점으로 사용한 직무연수는 여기에 입력할 수 없습니다. 유리한 한쪽에만 입력하세요.",
            "교사로 임용되기 전이나 다른 학교급에서 받은 직무연수는 제외하세요.",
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
            "공동작은 1997.7.8.까지의 입상실적이면 인원과 관계없이 1인작 점수를 선택하세요.",
            "자격연수 성적으로 이미 평정한 석사학위는 입력하지 마세요.",
            "석사학위 2개를 합산하려면 두 학위 모두 2005년 1학기까지 입학한 과정이고, 재학기간이 겹치지 않으며, 전공이 서로 달라야 합니다.",
            "근무시간에 수업하는 주간대학원의 학위는 소속 기관장의 승인을 받은 경우에만 인정합니다.",
            "입상 등급이 없거나 구분할 수 없는 연구대회 실적은 3등급으로 선택하세요. 다른 시·도에서만 인정하는 연구대회 실적은 제외하세요.",
        ],
    },
    {
        "code": "common_research_school",
        "category": "common_bonus",
        "name": "연구학교 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "월 0.018점 + 일 0.0006점(최대 1점). 선택가산점 8번과 합하여 최대 1점",
        "description": "교육부 지정 연구·시범·실험학교에서 근무한 기간을 기록합니다.",
        "fields": period_fields("연구학교명"),
        "notes": ["기간제교원으로 근무한 경력도 가산점 대상에 포함합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요. 선택가산점 8번 교육감 지정 연구학교와 겹치는 기간도 같습니다.",
            "2002.12.31.까지의 교육실습협력학교 유공교원 경력은 여기에 입력하세요.",
            SCHOOL_ABSENCE_CHECK,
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
        "manual_checks": [LEAVE_CHECK],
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
        "notes": [
            "1998.1.1. 이후에 이수하고 인사기록카드에 등재된 직무연수만 인정합니다.",
        ],
        "manual_checks": [
            "직무연수성적에 사용한 연수는 여기에 다시 입력할 수 없습니다.",
            "2015년까지는 1월부터 12월까지, 2016학년도는 2016.1.1.~2017.2.28., 그 뒤에는 3월부터 다음 해 2월까지를 한 학년도로 봅니다.",
            "같은 기관의 같은 과정을 1년 이내에 다시 이수했다면(2000.3.1. 이후) 인정하지 않습니다.",
            "2013.12.31.까지 받은 연수는 기간이 겹치면 하나만 인정될 수 있습니다.",
            "자격연수와 학위취득 실적은 제외합니다. 다만 연구실적으로 사용하지 않은 학위는 학점으로 인정될 수 있습니다.",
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
        "notes": [
            "1년에 0.1점만 인정합니다. 2013.1.1. 이후 선정된 학년도만 입력하세요.",
            "선택가산점 1번 보직교사와 합하여 최대 2점입니다. 넘는 점수는 보직교사 점수에서 뺍니다.",
        ],
    },
    {
        "code": "jeonbuk_head",
        "category": "regional_bonus",
        "name": "1. 보직교사 근무경력",
        "max_score": Decimal("1.5"),
        "scope": "regional",
        "formula": "월 0.018점 + 일 0.0006점(최대 1.5점). 1997.12.31.까지의 경력은 최대 1.08점(5년)",
        "score_note": "현재 점수는 공통가산점의 학교폭력 예방 실적과 합한 2점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "보직교사(부장교사)로 근무한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "1971.3.1. 이후 경력만 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1급 정교사 또는 전문상담교사(2005.9.1. 이전 취득) 자격을 갖춘 뒤의 보직교사 경력만 입력하세요.",
            "한센병 환자 자녀 학급을 담당한 경력과 겹치거나, 2001.12.31.까지 특수학급 담당 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_specialist",
        "category": "regional_bonus",
        "name": "2. 장학사·교육연구사 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "월 0.021점 + 일 0.0007점(최대 1점). 1997.12.31.까지의 경력은 최대 0.756점(3년)",
        "description": "장학사 또는 교육연구사로 근무한 기간을 기록합니다.",
        "fields": period_fields("기관명"),
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "도서·벽지 교육기관이나 교육행정기관에 근무한 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_island_remote",
        "category": "regional_bonus",
        "name": "3. 도서·벽지 근무경력",
        "max_score": Decimal("2.7"),
        "scope": "regional",
        "formula": "급지별 월·일 점수 합계(최대 2.7점). 4번, 5번 항목과 합하여 최대 3점",
        "score_note": "현재 점수는 3번, 4번, 5번 항목을 모두 합한 3점 상한 안에서 가장 먼저 반영합니다.",
        "description": "도서·벽지에 있는 교육기관과 교육행정기관에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "급지",
                required=True,
                input_type="select",
                help_text="근무 당시의 급지를 선택하세요. 근무 중 급지가 바뀌었다면 기간을 나누어 입력하세요.",
                choices=[
                    ("grade_ga", "가 지역"),
                    ("grade_na", "나 지역"),
                    ("grade_da", "다 지역"),
                    ("grade_ra", "라 지역"),
                ],
            ),
        },
        "rate_guide": {
            "title": "도서·벽지 급지별 평정표",
            "subtitle": "도서·벽지로 지정된 기간의 경력만 인정합니다.",
            "tables": [
                table(["급지", "월", "일"], [
                    ["가 지역", "0.053", "0.00176"],
                    ["나 지역", "0.045", "0.00150"],
                    ["다 지역", "0.036", "0.00120"],
                    ["라 지역", "0.023", "0.00076"],
                ]),
                table(["종전 구분", "현재 구분"], [
                    ["갑지 중 교육부 장관 지정", "가 지역"],
                    ["갑지", "나 지역"],
                    ["을지", "다 지역"],
                    ["병지", "라 지역"],
                ], "예전 급지 바꾸기"),
            ],
        },
        "notes": [
            "1967.4.1. 이후 경력만 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "다른 시·도에서 근무한 도서·벽지 경력도 법령의 급지를 기준으로 위 점수를 적용합니다.",
            "농어촌학교, 장학사·교육연구사, 한센병 환자 자녀 학교(학급), 특수학교·학급 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            SCHOOL_ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_rural",
        "category": "regional_bonus",
        "name": "4. 농어촌학교 근무경력",
        "max_score": Decimal("2.5"),
        "scope": "regional",
        "formula": "읍·면 지역 월 0.015점, 동 지역 월 0.013점. 2026.2.28.까지의 경력은 최대 2.5점, 2026.3.1. 이후 경력은 합계 1.25점이 될 때까지만 추가",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "농어촌학교와 농어촌 소재 교육지원청에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 지역",
                required=True,
                input_type="select",
                choices=[
                    ("town", "읍·면 지역 학교, 농어촌 소재 교육지원청"),
                    ("city", "6개 시 동 지역의 지정 학교"),
                ],
            ),
        },
        "rate_guide": {
            "title": "농어촌학교 평정표",
            "subtitle": "농어촌학교로 지정된 기간의 경력만 인정합니다.",
            "tables": [
                table(["근무 지역", "인정 기간", "월", "일"], [
                    ["읍·면 지역", "1995.3.1.부터", "0.015", "0.00050"],
                    ["6개 시 동 지역", "2003.1.1.부터", "0.013", "0.00043"],
                ]),
                table(["시", "동 지역 지정 학교"], [
                    ["전주", "만성(2015.2.28.까지), 초포, 미산, 문정, 대성(2023.2.28.까지), 용덕, 중인, 원동, 장동"],
                    ["군산", "문창·내흥(2023.2.28.까지), 해성, 새만금(2013.3.1.~2023.2.28.), 내초분교장(2011.2.28.까지)"],
                    ["익산", "이리남, 이리팔봉·이리신흥(2023.2.28.까지), 이리계문, 이리삼성, 이리석암"],
                    ["정읍", "교암, 영산, 서신, 정일, 내장, 다솜"],
                    ["남원", "왕치, 월락"],
                    ["김제", "김제북, 백석, 월성, 월촌"],
                ], "동 지역 지정 학교"),
            ],
            "footnotes": ["2014.2.28.까지의 경력은 최대 2.3점", "3번, 4번, 5번 항목을 합하여 최대 3점"],
        },
        "notes": [
            "도서·벽지 지정이 해제된 학교는 해제된 다음 날부터 농어촌학교로 봅니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1998.2.28.까지는 급지에 따라 인정 기간이 다릅니다. 5급지는 1995.3.1.부터, 3·4급지는 1996.3.1.부터 인정하며 1997.7.8.까지는 그 지역에 주민등록을 두고 실제로 거주하여 명부에 등재된 기간만 입력하세요. 1998.3.1.부터는 모든 농어촌학교를 인정합니다.",
            "교육지원청 근무는 2014.9.1.부터 진안·무주·장수·임실·순창·고창·부안, 2020.3.23.부터 완주만 인정합니다.",
            "도서·벽지, 한센병 환자 자녀 학교(학급), 특수학교·학급 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            SCHOOL_ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_school_size",
        "category": "regional_bonus",
        "name": "5. 그 밖의 공립학교 근무경력",
        "max_score": Decimal("2"),
        "scope": "regional",
        "formula": "학교 규모별 월·일 점수 합계(최대 2점). 3번, 4번 항목과 합하여 최대 3점",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "도서·벽지와 농어촌학교가 아닌 전북 공립초등학교에서 2024.3.1.부터 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "학교 규모",
                required=True,
                input_type="select",
                help_text="특수학급을 포함한 그 학년도 3월의 학급 수를 기준으로 선택하세요. 규모가 바뀌면 학년도별로 나누어 입력하세요.",
                choices=[
                    ("size_20", "20학급 이하"),
                    ("size_30", "21~30학급"),
                    ("size_42", "31~42학급"),
                    ("size_43", "43학급 이상"),
                ],
            ),
        },
        "rate_guide": {
            "title": "학교 규모별 평정표",
            "subtitle": "2024.3.1.부터의 경력만 인정합니다.",
            "tables": [
                table(["학교 규모", "월", "일"], [
                    ["20학급 이하", "0.009", "0.00030"],
                    ["21~30학급", "0.010", "0.00033"],
                    ["31~42학급", "0.011", "0.00036"],
                    ["43학급 이상", "0.012", "0.00040"],
                ]),
            ],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "도서·벽지나 농어촌학교 가산점을 받는 기간은 제외하세요.",
            SCHOOL_ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_homeroom",
        "category": "regional_bonus",
        "name": "6. 초등학교 담임교사 근무경력",
        "max_score": Decimal("0.24"),
        "scope": "regional",
        "formula": "월 0.002점 + 일 0.00006점(최대 0.24점)",
        "description": "2024.3.1.부터 초등학교 담임교사로 근무한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "국립초등학교 담임교사 경력도 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "담임이 바뀌면 임명된 날부터 새 담임교사의 경력으로 봅니다.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_special_education",
        "category": "regional_bonus",
        "name": "7. 한센병 환자 자녀 학교(학급) 및 특수학교·학급 근무경력",
        "max_score": Decimal("0.7"),
        "scope": "regional",
        "formula": "구분별 월·일 점수 합계(최대 0.7점)",
        "description": "한센병 환자 자녀 학교(학급), 특수학교, 특수학급에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                help_text="특수학급은 처음 맡은 날에 따라 배점이 다릅니다.",
                choices=[
                    ("hansen", "한센병 환자 자녀 학교·학급"),
                    ("special_school", "특수학교"),
                    ("special_class", "특수학급"),
                    ("special_class_new", "특수학급 (1994.9.22. 이후 새로 담당)"),
                ],
            ),
        },
        "rate_guide": {
            "title": "한센병 환자 자녀 학교(학급) 및 특수학교·학급 평정표",
            "subtitle": "인정 기간 안의 경력만 계산합니다.",
            "tables": [
                table(["구분", "인정 기간", "월", "일"], [
                    ["한센병 환자 자녀 학교·학급", "2011.12.31.까지", "0.0210", "0.00070"],
                    ["특수학교", "2008.12.31.까지", "0.0210", "0.00070"],
                    ["특수학급", "1995.2.28.까지", "0.0210", "0.00070"],
                    ["특수학급", "1995.3.1. ~ 2008.12.31.", "0.0105", "0.00035"],
                    ["특수학급 (새로 담당)", "1994.9.22. ~ 2008.12.31.", "0.0105", "0.00035"],
                ]),
            ],
        },
        "manual_checks": [
            MERIT_CHECK,
            "도서·벽지, 농어촌학교 경력과 겹치거나 이 항목끼리 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_designated_school",
        "category": "regional_bonus",
        "name": "8. 교육감 지정 연구학교 근무경력",
        "max_score": RESEARCH_SCHOOL_COMBINED_CAP,
        "scope": "regional",
        "formula": "월 0.008점 + 일 0.00026점. 공통가산점 연구학교와 합하여 최대 1점",
        "score_note": "현재 점수는 공통가산점의 연구학교 근무경력과 합산한 1점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "교육감이 지정한 연구·시범·실험학교에서 근무한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "1973.1.1. 이후 경력만 인정합니다. 급식시범학교는 1979.1.1.부터 1982.3.19.까지, 1984.3.1. 이후 교육감 지정 학교, 1984.6.26.부터 1994.9.21.까지 문화체육부 지정 학교를 인정합니다.",
            "2003.1.1.부터 2003.12.31.까지의 교육실습협력학교 유공교원 경력은 여기에 입력합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1977년까지는 교감과 연구부장만, 1978년부터 1997년까지는 유공교원 명부에 등재된 사람만 인정합니다. 1998년부터는 근무한 기간을 모두 인정합니다.",
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요.",
            SCHOOL_ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeonbuk_certificate",
        "category": "regional_bonus",
        "name": "9. 국가기술자격증",
        "max_score": Decimal("0.3"),
        "scope": "regional",
        "formula": "가장 유리한 자격증 하나 0.3점·0.2점·0.1점",
        "description": "정보화 관련 국가기술자격증 등을 기록합니다.",
        "selection_guide": "자격증이 여러 개이면 점수가 가장 높은 하나만 반영합니다.",
        "fields": {
            "label": field("자격증명", required=True),
            "event_date": field("취득일", input_type="date"),
            "variant": field(
                "자격 등급",
                required=True,
                input_type="select",
                choices=[
                    ("level_1", "0.3점 자격증"),
                    ("level_2", "0.2점 자격증"),
                    ("level_3", "0.1점 자격증"),
                ],
            ),
        },
        "rate_guide": {
            "title": "국가기술자격증 평정표",
            "subtitle": "종전 자격증 이름은 현재 자격증 등급에 맞추어 선택하세요.",
            "tables": [
                table(["점수", "대상 자격증"], [
                    ["0.3", "정보관리기술사, 컴퓨터시스템응용기술사, 정보처리(산업)기사, 정보통신(산업)기사, 사무자동화산업기사, 임베디드기사, 전자계산기제어산업기사 등 산업기사 이상, 워드프로세서 1급(단일등급), 문서실무사·컴퓨터활용능력·전산회계운용사·전자상거래관리사 1급"],
                    ["0.2", "정보기기운용기능사, 프로그래밍기능사(정보처리기능사), 컴퓨터그래픽기능사 등 기능사, 워드프로세서·문서실무사·컴퓨터활용능력·전산회계운용사·전자상거래관리사 2급"],
                    ["0.1", "워드프로세서·문서실무사·컴퓨터활용능력·전산회계운용사 3급"],
                ]),
            ],
            "footnotes": ["문서실무사는 2019.6.21.까지 취득분만 인정", "전자계산기제어산업기사는 2025.12.31.까지 취득분만 인정"],
        },
        "manual_checks": [
            "교감 등 상위 직위에서 취득한 자격증은 같은 종목의 더 높은 등급일 때만 새로 인정합니다.",
            "문서실무사 자격증은 유효기간이 5년이므로 갱신했는지 확인하세요.",
        ],
    },
    {
        "code": "jeonbuk_teaching_practice",
        "category": "regional_bonus",
        "name": "10-1. 교육실습협력학교 유공교원",
        "max_score": STUDENT_GUIDANCE_COMBINED_CAP,
        "scope": "regional",
        "formula": "학년도별 근무 월수 × 0.0075점(12개월 0.09점). 10-2번과 합하여 최대 0.2점",
        "score_note": GUIDANCE_SCORE_NOTE,
        "description": "교육실습협력학교에서 교육실습생을 지도한 학년도와 근무 월수를 기록합니다.",
        "selection_guide": "1년을 모두 근무하면 0.09점(월 0.01점 × 9개월)이고, 중간에 옮겼다면 근무 월수의 비율로 계산합니다.",
        "fields": {
            "institution": field("학교명", required=True),
            "year": field("학년도", required=True, input_type="number", min=2004, max=ASSESSMENT_SCHOOL_YEAR, step=1),
            "value": field("근무 월수", required=True, input_type="number", min=1, max=12, step=1),
        },
        "notes": [
            "2004.1.1. 이후 실적만 인정합니다. 그 전의 실적은 연구학교 근무경력에 입력합니다.",
        ],
        "manual_checks": [
            MERIT_CHECK,
            "교육실습생을 지도하지 않은 기간은 제외하세요.",
        ],
    },
    {
        "code": "jeonbuk_youth",
        "category": "regional_bonus",
        "name": "10-2. 청소년단체 지도실적",
        "max_score": STUDENT_GUIDANCE_COMBINED_CAP,
        "scope": "regional",
        "formula": "연 0.025점. 10-1번과 합하여 최대 0.2점",
        "score_note": GUIDANCE_SCORE_NOTE,
        "description": "2017.12.31.까지 청소년단체를 지도하여 가산점을 받은 연도를 기록합니다.",
        "fields": {
            "institution": field("학교명", required=True),
            "year": field("연도", required=True, input_type="number", min=1980, max=2017, step=1),
        },
        "notes": [
            "1년에 0.025점만 인정합니다. 2018년부터의 실적은 인정하지 않습니다.",
        ],
        "manual_checks": [
            "2년 이상 등록하고 연간 100시간 이상 지도한 뒤, 3년째부터 연간 100시간 이상 지도한 연도만 입력하세요. 처음 2년은 입력하지 않습니다.",
        ],
    },
    {
        "code": "jeonbuk_sports_guidance",
        "category": "regional_bonus",
        "name": "11. 체육지도 유공교원",
        "max_score": Decimal("0.4"),
        "scope": "regional",
        "formula": "입상 등급별 0.144점·0.12점·0.1점, 1년에 1건(최대 0.4점)",
        "description": "전국체전과 전국소년체전 입상 학생을 지도하고 보고서가 입선한 실적을 기록합니다.",
        "selection_guide": "같은 학년도의 실적은 점수가 가장 높은 1건만 반영합니다. 반영하지 않은 기록에는 이유를 표시합니다.",
        "fields": {
            "label": field("대회명", required=True),
            "event_date": field("입상일", required=True, input_type="date", min="2004-01-01"),
            "variant": field(
                "입상 등급",
                required=True,
                input_type="select",
                choices=[
                    ("rank_1", "전국대회 1위 입상"),
                    ("rank_2", "전국대회 2위 입상"),
                    ("rank_3", "전국대회 3위 입상"),
                ],
            ),
        },
        "rate_guide": {
            "title": "체육지도 유공교원 평정표",
            "subtitle": "종목과 관계없이 1년에 1건만 인정합니다.",
            "tables": [
                table(["입상 등급", "점수"], [
                    ["1위", "0.144"],
                    ["2위", "0.120"],
                    ["3위", "0.100"],
                ]),
            ],
        },
        "notes": [
            "2004.1.1. 이후 실적만 인정합니다.",
        ],
        "manual_checks": [
            "연구실적이 이미 3점 만점을 넘은 교원만 해당합니다.",
            "학생 지도실적 보고서(학교체육 우수지도 사례 논문)를 내어 입선한 실적만 입력하세요.",
        ],
    },
]

ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
CATEGORY_BY_CODE = {category["code"]: category for category in CATEGORIES}
for item in ITEMS:
    item.update(rule_region="jeonbuk", rule_year=CURRENT_RULE_YEAR, manual_label=MANUAL_LABEL)
    if "rate_guide" in item:
        item["rate_guide"]["after"] = "variant" if "variant" in item["fields"] else "end_date"
for category in CATEGORIES:
    category["items"] = [item for item in ITEMS if item["category"] == category["code"]]
