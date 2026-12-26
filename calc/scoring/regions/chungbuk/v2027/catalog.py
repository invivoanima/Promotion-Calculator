"""Chungbuk 2027 input definitions, rate tables and category/item limits.

Besides the input fields, an item may hold data for calc/new/region_score_item.html:
``selection_guide`` (which records are counted), ``score_note`` (how the item score
is adjusted), ``rate_guide`` (tables shown under the 구분 field) and
``manual_checks`` (rules shown on screen but not calculated automatically).
"""
from decimal import Decimal
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, JOB_TRAINING_START, MANUAL_LABEL,
    DUTY_COMBINED_CAP, EDUCATION_COMBINED_CAP, RESEARCH_SCHOOL_COMBINED_CAP, SCHOOL_LOCATION_COMBINED_CAP,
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
        "name": "충북 선택가산점",
        "short_name": "선택가산점",
        "max_score": Decimal("9.383"),
        "description": "충북 초등교사에게 적용되는 선택가산점을 기록합니다.",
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
LOCATION_SCORE_NOTE = "현재 점수는 도서·벽지, 농촌교육진흥학교, 지역사회학교 경력을 모두 합한 2점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다."
LOCATION_CHECK = "도서·벽지, 농촌교육진흥학교, 지역사회학교, 한센병 환자 자녀 학급, 특수학교·학급 경력끼리 겹치는 기간은 유리한 하나만 입력하세요."
EDUCATION_SCORE_NOTE = "현재 점수는 10번 항목(10-1부터 10-3까지)을 모두 합한 1.5점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다."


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
            "이전 충북 화면에 입력한 교감 자격연수 성적은 기준이 달라 이어서 계산하지 않습니다. 1급 정교사 자격연수 성적을 새로 입력해주세요.",
        ],
        "manual_checks": [
            "전문상담교사 또는 1급 정교사 자격 취득 후의 사서교사 자격연수 성적으로 대신할 수 있습니다. 하나만 입력하세요.",
            "교육대학원 등의 석사학위로 1급 정교사 자격을 취득했다면 그 성적을 사용할 수 있습니다. 이때 그 학위는 연구실적에 다시 쓸 수 없습니다.",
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
            "해당 직위에서 최근 10년 이내에 수료한 60시간 이상의 직무연수만 인정됩니다.",
            "만점의 60% 미만인 성적은 평정하지 않습니다.",
            "120시간이나 180시간 이상의 연수도 1회로 봅니다.",
            "한국사 자격요건에 사용한 연수라도 자동으로 가져오지 않으며 이 화면에서 별도로 입력합니다.",
        ],
        "manual_checks": [
            "이 항목에 사용한 직무연수는 공통가산점의 연수 학점에 함께 쓸 수 없습니다. 유리한 한쪽에만 입력하세요.",
            "같거나 비슷한 과정을 다시 이수했다면 인정되지 않을 수 있으니 교육청 안내를 확인하세요.",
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
            "석사학위 2개를 합산하려면 두 학위 모두 2005년 1학기까지 입학한 과정이어야 하며 전공이 서로 달라야 합니다.",
            "근무시간에 수업하는 주간대학원의 학위는 소속 기관장의 승인을 받은 경우에만 인정합니다.",
        ],
    },
    {
        "code": "common_research_school",
        "category": "common_bonus",
        "name": "연구학교 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "월 0.018점 + 일 0.0006점(최대 1점). 선택가산점 1번과 합하여 최대 1.25점",
        "description": "교육부 지정 연구·시범·실험학교에서 근무한 기간을 기록합니다.",
        "fields": period_fields("연구학교명"),
        "notes": ["기간제교원으로 근무한 경력도 가산점 대상에 포함합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "교육실습협력학교, 신설·이전개교 학교, 근무여건배려학교(급), 다른 연구학교 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            LEAVE_CHECK,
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
            "학점으로 기록·관리되는 직무연수만 인정합니다.",
        ],
        "manual_checks": [
            "직무연수성적에 사용한 연수는 여기에 다시 입력할 수 없습니다.",
            "2015년까지는 1월부터 12월까지, 2016학년도는 2016.1.1.~2017.2.28., 그 뒤에는 3월부터 다음 해 2월까지를 한 학년도로 봅니다.",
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
        "manual_checks": [
            "2014.1.1. 이후에는 선택가산점 10-3번 유공 교사 실적과 같은 해에 겹치면 하나만 인정합니다. 공통가산점을 우선하므로 여기에만 입력하세요.",
        ],
    },
    {
        "code": "chungbuk_designated_school",
        "category": "regional_bonus",
        "name": "1. 교육감 지정 연구학교·교육실습협력학교 유공경력",
        "max_score": RESEARCH_SCHOOL_COMBINED_CAP,
        "scope": "regional",
        "formula": "월 0.01점 + 일 0.00033점. 공통가산점 연구학교와 합하여 최대 1.25점",
        "score_note": "현재 점수는 공통가산점의 연구학교 근무경력과 합산한 1.25점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "교육감이 지정한 연구학교와 교육실습협력학교에서 유공교원으로 인정받은 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            MERIT_CHECK,
            "연구학교, 교육실습협력학교, 신설·이전개교 학교, 근무여건배려학교(급) 경력끼리 겹치는 기간은 유리한 하나만 입력하세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_leadership",
        "category": "regional_bonus",
        "name": "2. 보직교사·교육전문직원 근무경력",
        "max_score": Decimal("1.61"),
        "scope": "regional",
        "formula": "월 0.015점 + 일 0.0005점(최대 1.25점) + 1.25점을 채운 뒤의 초과 경력 월 0.01점 + 일 0.00033점(최대 0.36점) = 최대 1.61점",
        "score_note": "현재 점수는 모든 기록의 기간을 더해 1.25점까지 계산한 뒤, 2022.3.1. 이후의 남은 기간을 초과 경력으로 계산한 값입니다. 그래서 기록점수를 그대로 더한 값과 다를 수 있습니다.",
        "description": "보직교사, 장학사·교육연구사(임기제 제외), 늘봄지원실장으로 근무한 기간을 기록합니다.",
        "fields": period_fields(),
        "rate_guide": {
            "title": "보직교사·교육전문직원 평정표",
            "subtitle": "초과 경력은 자동으로 나누어 계산합니다.",
            "tables": [
                table(["구분", "상한", "월", "일"], [
                    ["보직교사·교육전문직원 경력", "1.25", "0.015", "0.0005"],
                    ["초과 경력", "0.36", "0.010", "0.00033"],
                ]),
            ],
            "footnotes": ["초과 경력은 2022.3.1. 이후 경력만 인정"],
        },
        "notes": [
            "초과 경력 점수는 9번 전담 근무경력의 1.2점 상한에 포함됩니다. 9번 점수가 그만큼 줄어들 수 있습니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "보직교사 경력은 1급 정교사 자격을 갖춘 뒤의 기간만 입력하세요.",
            "임기제 장학사·교육연구사 경력은 9번에 입력하세요.",
            "보직교사는 한센병 환자 자녀 학급, 교무기획담당, 학교과학관·발명교실 전담, 교육청 등 파견(겸임), 교감 직무대리 경력과, 장학사·교육연구사는 도서·벽지 교육기관 근무경력과 겹치는 기간을 유리한 하나만 입력하세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_island_remote",
        "category": "regional_bonus",
        "name": "3. 도서·벽지 근무경력",
        "max_score": Decimal("1.65"),
        "scope": "regional",
        "formula": "급지별 월·일 점수 합계(최대 1.65점). 4번, 5번 항목과 합하여 최대 2점",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "도서·벽지 학교에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "급지",
                required=True,
                input_type="select",
                help_text="다른 시·도에서 근무한 도서·벽지 경력은 충북 점수의 50%만 인정합니다.",
                choices=[
                    ("grade_ga", "가 지역"),
                    ("grade_na", "나 지역"),
                    ("grade_da", "다 지역"),
                    ("grade_ra", "라 지역"),
                    ("other_ga", "가 지역 (다른 시·도, 50%)"),
                    ("other_na", "나 지역 (다른 시·도, 50%)"),
                    ("other_da", "다 지역 (다른 시·도, 50%)"),
                    ("other_ra", "라 지역 (다른 시·도, 50%)"),
                ],
            ),
        },
        "rate_guide": {
            "title": "도서·벽지 급지별 평정표",
            "subtitle": "도서·벽지로 지정된 기간의 경력만 인정합니다.",
            "tables": [
                table(["급지", "월", "일"], [
                    ["가 지역", "0.0400", "0.00130"],
                    ["나 지역", "0.0330", "0.00110"],
                    ["다 지역", "0.0270", "0.00090"],
                    ["라 지역", "0.0200", "0.00060"],
                ], "충북"),
                table(["급지", "월", "일"], [
                    ["가 지역", "0.0200", "0.00065"],
                    ["나 지역", "0.0165", "0.00055"],
                    ["다 지역", "0.0135", "0.00045"],
                    ["라 지역", "0.0100", "0.00030"],
                ], "다른 시·도(50%)"),
            ],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            LOCATION_CHECK,
            "장학사·교육연구사, 학교과학관·발명교실 전담, 교육청 등 파견(겸임) 경력과 겹치는 기간도 유리한 하나만 입력하세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_rural",
        "category": "regional_bonus",
        "name": "4. 농촌교육진흥학교 근무경력",
        "max_score": Decimal("1.65"),
        "scope": "regional",
        "formula": "급지별 월·일 점수 합계(최대 1.65점). 3번, 5번 항목과 합하여 최대 2점",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "충북 농촌교육진흥학교에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "급지",
                required=True,
                input_type="select",
                help_text="2021.3.1.에 급지가 바뀌었습니다. 그 전후로 근무했다면 기간을 나누어 입력하세요.",
                choices=[
                    ("grade_ga", "가급지"),
                    ("grade_na", "나급지"),
                    ("grade_da", "다급지"),
                ],
            ),
        },
        "rate_guide": {
            "title": "농촌교육진흥학교 평정표",
            "subtitle": "학교 이름은 2026.3.1. 이후 지정 기준이며, 여기에 없는 농촌교육진흥학교는 가급지입니다.",
            "tables": [
                table(["급지", "월", "일"], [
                    ["가", "0.012", "0.00040"],
                    ["나", "0.008", "0.00026"],
                    ["다", "0.004", "0.00013"],
                ]),
                table(["지역", "나급지·다급지 학교"], [
                    ["청주", "나급지: 미원, 가덕, 남일, 신송, 동화, 문의, 현도, 남이, 강내, 오송, 옥산, 오창, 북이, 내수, 수성(구성분교 포함), 각리, 비봉, 만수, 청원, 창리, 양청, 청주소로, 생명, 오송솔미, 솔강, 교원대부설월곡 / 다급지: 두산, 외천, 부강"],
                    ["충주", "나급지: 세성, 대소원, 동량, 대미, 주덕"],
                    ["보은", "나급지: 보은삼산, 동광"],
                    ["옥천", "나급지: 죽향, 삼양, 장야"],
                    ["영동", "나급지: 영동, 이수, 부용"],
                    ["진천", "나급지: 진천상산, 진천삼수"],
                    ["괴산·증평", "나급지: 괴산명덕, 동인, 증평, 삼보"],
                    ["음성", "나급지: 수봉, 남신, 무극, 용천, 평곡"],
                ], "나급지와 다급지 초등학교"),
            ],
        },
        "notes": [
            "1995.3.1. 이후 경력만 인정합니다. 다른 시·도에서 근무한 경력은 인정하지 않습니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1995.3.1.부터 1997.12.31.까지는 학교가 있는 지역에 주민등록을 두고 실제로 거주한 기간만 입력하세요.",
            "2021.2.28.까지의 급지는 지금 표와 다를 수 있으니 근무 당시의 급지를 교육청 자료에서 확인하세요.",
            LOCATION_CHECK,
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_community_school",
        "category": "regional_bonus",
        "name": "5. 지역사회학교 근무경력",
        "max_score": Decimal("0.53"),
        "scope": "regional",
        "formula": "지역별 월·일 점수 합계(최대 0.53점). 3번, 4번 항목과 합하여 최대 2점",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "제천·청주·충주 동 지역의 지역사회학교에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "지역",
                required=True,
                input_type="select",
                choices=[
                    ("jecheon", "제천 동 지역"),
                    ("cheongju_chungju", "청주·충주 동 지역"),
                ],
            ),
        },
        "rate_guide": {
            "title": "지역사회학교 평정표",
            "subtitle": "인정 기간 안의 경력만 계산합니다.",
            "tables": [
                table(["지역", "인정 기간", "월", "일"], [
                    ["제천 동 지역", "2005.1.1.부터", "0.0053", "0.00017"],
                    ["청주·충주 동 지역", "2021.3.1.부터", "0.0040", "0.00013"],
                ]),
            ],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "휴직이나 파견 등 실제로 근무하지 않은 기간은 제외하고 입력하세요.",
            LOCATION_CHECK,
        ],
    },
    {
        "code": "chungbuk_hansen_school",
        "category": "regional_bonus",
        "name": "6. 한센병 환자 자녀 학교(학급) 근무경력",
        "max_score": Decimal("0.8"),
        "scope": "regional",
        "formula": "월 0.015점 + 일 0.0005점(최대 0.8점)",
        "description": "한센병 환자 자녀 학교 또는 학급을 담당한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "2008.12.31.까지의 경력만 인정합니다.",
        ],
        "manual_checks": [
            LOCATION_CHECK,
            "보직교사와 9번 전담 근무경력에 해당하는 기간과 겹치면 유리한 하나만 입력하세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_special_education",
        "category": "regional_bonus",
        "name": "7. 특수학교·특수학급 근무경력",
        "max_score": Decimal("0.8"),
        "scope": "regional",
        "formula": "구분별 월·일 점수 합계(최대 0.8점)",
        "description": "특수학교와 특수학급에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[
                    ("special_school", "특수학교"),
                    ("special_class", "특수학급"),
                ],
            ),
        },
        "rate_guide": {
            "title": "특수학교·특수학급 평정표",
            "subtitle": "2007.12.31.까지의 경력만 계산합니다.",
            "tables": [
                table(["구분", "월", "일"], [
                    ["특수학교", "0.0150", "0.00050"],
                    ["특수학급", "0.0075", "0.00025"],
                ]),
            ],
        },
        "manual_checks": [
            LOCATION_CHECK,
            "학교과학관·발명교실 전담, 교육청 등 파견(겸임) 경력과 겹치는 기간도 유리한 하나만 입력하세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_certificate",
        "category": "regional_bonus",
        "name": "8. 국가기술자격·해기사면허·정보 관련 자격증",
        "max_score": Decimal("0.583"),
        "scope": "regional",
        "formula": "가장 유리한 자격증 하나 0.5점·0.4점·0.3점 + 교원정보활용기능장 0.083점(최대 0.583점)",
        "description": "국가기술자격증, 해기사면허증, 정보 관련 자격증, 교원정보활용기능장을 기록합니다.",
        "selection_guide": "자격증이 여러 개이면 점수가 가장 높은 하나만 반영하고, 교원정보활용기능장은 따로 더합니다.",
        "fields": {
            "label": field("자격증명", required=True),
            "event_date": field("취득일", input_type="date"),
            "variant": field(
                "자격 등급",
                required=True,
                input_type="select",
                choices=[
                    ("level_1", "1급 해당 · 0.5점"),
                    ("level_2", "2급 해당 · 0.4점"),
                    ("level_3", "3급 해당 · 0.3점"),
                    ("teacher_it", "교원정보활용기능장 · 0.083점"),
                ],
            ),
        },
        "rate_guide": {
            "title": "자격증 평정표",
            "subtitle": "당해 직위에서 취득한 자격증만 인정합니다.",
            "tables": [
                table(["점수", "대상 자격증"], [
                    ["0.5", "기술사, 기능장, 기사, 산업기사, 전문사무, 해기사면허 1~3급, 워드프로세서 1급, 컴퓨터활용능력 1급"],
                    ["0.4", "기능사, 해기사면허 4급 이하, 소형선박조종사, 워드프로세서 2급, 컴퓨터활용능력 2급"],
                    ["0.3", "기능·기술 분야 3급, 워드프로세서 3급, 컴퓨터활용능력 3급"],
                    ["0.083", "교원정보활용기능장(1999.1.1. 이후 취득, 충북)"],
                ]),
            ],
        },
        "manual_checks": [
            "교사로 임용되기 전에 취득한 자격증은 제외하세요.",
            "정보 관련 민간자격증은 국가 공인 유효기간 안에 취득한 것만 인정합니다.",
        ],
    },
    {
        "code": "chungbuk_duty",
        "category": "regional_bonus",
        "name": "9. 전담 근무경력",
        "max_score": DUTY_COMBINED_CAP,
        "scope": "regional",
        "formula": "구분별 월·일 점수를 구분별 상한까지 계산하고 모두 합하여 최대 1.2점(2번의 초과 경력 점수 포함)",
        "score_note": "현재 점수는 구분별 상한을 적용하고, 2번 보직교사·교육전문직원의 초과 경력 점수와 합한 1.2점 상한까지 적용한 값입니다. 각 기록점수는 상한 적용 전의 값입니다.",
        "description": "교육청 파견·겸임, 학교과학관·발명교실 전담 등 아래 표에 있는 충북의 근무경력을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[
                    ("office", "교육청 등 파견(겸임) 또는 근무"),
                    ("science", "학교과학관·발명교실 전담"),
                    ("academic_planning", "교무기획담당 교사"),
                    ("term_basic", "임기제 장학사·교육연구사 기본경력(2년)"),
                    ("term_extended", "임기제 장학사·교육연구사 연장경력"),
                    ("new_school", "신설·이전개교 첫해 근무"),
                    ("considerate_school", "근무여건배려학교(급) 담당"),
                    ("acting_vice_principal", "교감 직무대리"),
                ],
            ),
        },
        "rate_guide": {
            "title": "전담 근무경력 평정표",
            "subtitle": "구분별 상한을 먼저 적용합니다.",
            "tables": [
                table(["구분", "상한", "월", "일"], [
                    ["도교육청·직속기관·교육지원청·영재교육원 파견(겸임) 또는 근무", "0.65", "0.0150", "0.00050"],
                    ["학교과학관·발명교실 전담(담당)", "0.65", "0.0150", "0.00050"],
                    ["교무기획담당 교사(보직교사를 둘 수 없는 초등학교)", "1.00", "0.0075", "0.00025"],
                    ["임기제 장학사·교육연구사 기본경력(2년)", "0.96", "0.0200", "0.00060"],
                    ["임기제 장학사·교육연구사 연장경력", "0.96", "0.0270", "0.00090"],
                    ["신설·이전개교 첫해(1년)", "0.14", "0.0040", "0.00013"],
                    ["근무여건배려학교(급) 담당", "0.12", "0.0027", "0.00009"],
                    ["교감 직무대리(2022.3.1.부터)", "0.65", "0.0150", "0.00050"],
                ]),
            ],
            "footnotes": ["임기제 기본경력과 연장경력은 합하여 0.96점까지"],
        },
        "notes": [
            "충북 소재 학교와 기관의 경력만 인정합니다. 교육지원청 파견 또는 근무는 2017.9.1.부터 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "신설·이전개교 경력은 문을 연 첫해 1년 동안 실제로 근무한 기간만 입력하세요.",
            "늘봄지원실장 경력은 여기가 아니라 2번에 입력하세요.",
            "보직교사, 한센병 환자 자녀 학급과 겹치거나 이 항목끼리 겹치는 기간은 유리한 하나만 입력하세요. 파견(겸임)과 학교과학관·발명교실은 도서·벽지, 특수학교·학급 경력과도, 신설·이전개교와 근무여건배려학교는 연구학교·교육실습협력학교 경력과도 겹쳐 인정하지 않습니다.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_youth",
        "category": "regional_bonus",
        "name": "10-1. 청소년단체활동 지도 유공",
        "max_score": Decimal("0.16"),
        "scope": "regional",
        "formula": "월 0.0027점 + 일 0.00009점(최대 0.16점). 10번 항목을 합하여 최대 1.5점",
        "score_note": EDUCATION_SCORE_NOTE,
        "description": "2020.2.29.까지 청소년단체활동을 지도한 유공 교사 경력을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "2020.2.29.까지의 실적만 반영합니다. 2027.3.1. 이후의 새 실적은 취득한 학년도로부터 3년이 지난 학년도의 평정부터 반영합니다.",
        ],
        "manual_checks": [
            "2011.12.31.까지는 처음 3년을 빼고 4년째부터 인정합니다. 그 3년은 입력하지 마세요.",
            LEAVE_CHECK,
        ],
    },
    {
        "code": "chungbuk_textbook",
        "category": "regional_bonus",
        "name": "10-2. 국정교과서·교육감 인정도서 집필",
        "max_score": Decimal("0.4"),
        "scope": "regional",
        "formula": "1년 1종 0.132점(최대 0.264점). 2010.12.31.까지의 실적은 최대 0.4점. 10번 항목을 합하여 최대 1.5점",
        "score_note": EDUCATION_SCORE_NOTE,
        "description": "국정교과서와 충북교육감 인정도서를 집필한 실적을 기록합니다.",
        "selection_guide": "같은 연도의 실적은 1종만 반영합니다.",
        "fields": {
            "label": field("도서명", required=True),
            "event_date": field("심의 완료일", required=True, input_type="date", max="2021-02-28"),
        },
        "notes": [
            "2021.2.28.까지 심의가 끝난 실적만 인정합니다.",
        ],
    },
    {
        "code": "chungbuk_merit",
        "category": "regional_bonus",
        "name": "10-3. 교육력 제고 유공 교사",
        "max_score": Decimal("1.2"),
        "scope": "regional",
        "formula": "구분별 연 0.1점(각 최대 0.5점), 세 가지를 합하여 최대 1.2점. 10번 항목을 합하여 최대 1.5점",
        "score_note": EDUCATION_SCORE_NOTE,
        "description": "학력신장, 생활(인성)지도, 특기적성 지도 유공 교사로 선정된 학년도를 기록합니다.",
        "selection_guide": "같은 구분은 2년 연속 인정하지 않으므로 이어지는 학년도는 하나를 건너뛰고 반영합니다.",
        "fields": {
            "label": field("실적명", required=True),
            "year": field("학년도", required=True, input_type="number", min=1990, max=ASSESSMENT_SCHOOL_YEAR, step=1),
            "variant": field(
                "유공 구분",
                required=True,
                input_type="select",
                choices=[
                    ("achievement", "학력신장 유공"),
                    ("guidance", "생활(인성)지도 유공"),
                    ("talent", "특기적성 지도 유공"),
                ],
            ),
        },
        "manual_checks": [
            "충북교육청이 유공 교사로 선정한 실적만 입력하세요.",
            "같은 학년도에 여러 유공 실적이 겹치거나 학교폭력 예방 실적(2014.1.1. 이후)과 겹치면 하나만 입력하세요.",
        ],
    },
]

ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
CATEGORY_BY_CODE = {category["code"]: category for category in CATEGORIES}
for item in ITEMS:
    item.update(rule_region="chungbuk", rule_year=CURRENT_RULE_YEAR, manual_label=MANUAL_LABEL)
    if "rate_guide" in item:
        item["rate_guide"]["after"] = "variant" if "variant" in item["fields"] else "end_date"
for category in CATEGORIES:
    category["items"] = [item for item in ITEMS if item["category"] == category["code"]]
