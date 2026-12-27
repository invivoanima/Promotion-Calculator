"""Jeju 2027 input definitions, rate tables and category/item limits.

Besides the input fields, an item may hold data for calc/new/region_score_item.html:
``selection_guide`` (which records are counted), ``score_note`` (how the item score
is adjusted), ``rate_guide`` (tables shown under the 구분 field) and
``manual_checks`` (rules shown on screen but not calculated automatically).
"""
from decimal import Decimal
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, JOB_TRAINING_START, MANUAL_LABEL,
    ISLAND_SPECIAL_COMBINED_CAP, RESEARCH_SCHOOL_COMBINED_CAP,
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
        "name": "제주 선택가산점",
        "short_name": "선택가산점",
        "max_score": Decimal("7.756"),
        "description": "제주 초등교사에게 적용되는 선택가산점을 기록합니다.",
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
ABSENCE_CHECK = "모든 휴직 기간과 직위해제·정직 기간은 제외하고 입력하세요."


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
            "평정점이 없는 학년도는 그 앞뒤 학년도 평정점의 평균을 사용합니다. 그 이전 평정점도 없으면 이전 점수를 85점으로 보고 평균을 냅니다.",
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
            "이전 제주 화면에 입력한 교감 자격연수 성적은 기준이 달라 이어서 계산하지 않습니다. 1급 정교사 자격연수 성적을 새로 입력해주세요.",
        ],
        "manual_checks": [
            "전문상담교사 또는 1급 정교사 자격 취득 후의 사서교사 자격연수 성적으로 대신할 수 있습니다. 하나만 입력하세요.",
            "교육대학원 등의 석사학위로 1급 정교사 자격을 취득했다면 그 성적을 사용할 수 있습니다. 이때 그 학위는 연구실적에 다시 쓸 수 없습니다. 1급 정교사 자격을 취득한 뒤에 받은 석사학위 성적으로는 대신할 수 없습니다.",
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
            "입상 등급이 없거나 구분할 수 없는 연구대회 실적은 3등급으로 선택하세요.",
            "학생을 지도한 공적으로 받은 지도교사상이나 표창은 연구실적이 아닙니다.",
        ],
    },
    {
        "code": "common_research_school",
        "category": "common_bonus",
        "name": "연구학교 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "월 0.018점 + 일 0.0006점(최대 1점). 선택가산점 5번과 합하여 최대 1.25점",
        "description": "교육부 지정 연구·시범·실험학교에서 근무한 기간을 기록합니다.",
        "fields": period_fields("연구학교명"),
        "notes": ["기간제교원으로 근무한 경력도 가산점 대상에 포함합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요. 교육감 지정 연구학교 경력과 겹치는 기간도 같습니다.",
            ABSENCE_CHECK,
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
        "manual_checks": [
            ABSENCE_CHECK,
        ],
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
        "notes": ["1998.3.1. 이후에 이수한 직무연수만 인정합니다. 연수 종료일을 기준으로 학년도를 정합니다."],
        "manual_checks": [
            "직무연수성적에 사용한 연수는 여기에 다시 입력할 수 없습니다.",
            "2015년까지는 1월부터 12월까지, 2016학년도는 2016.1.1.~2017.2.28., 그 뒤에는 3월부터 다음 해 2월까지를 한 학년도로 봅니다.",
            "교육활동과 관련이 없는 연수, 등록되지 않은 기관이 주최한 연수, 이수를 증빙할 수 없는 연수는 제외하세요.",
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
        "code": "jeju_head",
        "category": "regional_bonus",
        "name": "1. 보직교사 근무경력",
        "max_score": Decimal("2"),
        "scope": "regional",
        "formula": "월 0.021점 + 일 0.0007점(최대 2점). 1997.12.31.까지는 1.25점, 2013.2.28.까지는 1.75점이 상한",
        "description": "1급 정교사로서 보직교사를 맡은 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "1971.3.1. 이후 경력만 인정합니다.",
            "유·초등은 2027.2.28.까지 2점을 넘는 점수를 인정하지 않습니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1급 정교사 자격을 갖춘 뒤의 보직교사 경력만 입력하세요.",
            "한센병 환자 자녀 학급, 특수학급, 통합교육 학급 담당 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeju_specialist",
        "category": "regional_bonus",
        "name": "2. 장학사·교육연구사 근무경력",
        "max_score": Decimal("1.25"),
        "scope": "regional",
        "formula": "월 0.021점 + 일 0.0007점(최대 1.25점)",
        "description": "장학사 또는 교육연구사로 근무한 기간을 기록합니다.",
        "fields": period_fields("기관명"),
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeju_island_remote",
        "category": "regional_bonus",
        "name": "3. 도서·벽지 교육기관 근무경력",
        "max_score": Decimal("1.75"),
        "scope": "regional",
        "formula": "시기와 급지별 월·일 점수 합계(최대 1.75점). 4번과 합하여 최대 2점",
        "description": "도서·벽지에 있는 학교나 교육행정기관에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 지역과 급지",
                required=True,
                input_type="select",
                help_text="근무한 시기에 맞는 구분을 선택하세요. 시기가 이어지면 기간을 나누어 입력하세요.",
                choices=[
                    ("jeju_a", "제주 A급지 · 마라도, 추자도"),
                    ("jeju_b", "제주 B급지 · 가파도"),
                    ("jeju_c", "제주 C급지 · 비양도"),
                    ("jeju_d", "제주 D급지 · 우도"),
                    ("jeju_e", "제주 E급지 · 선인분교"),
                    ("other_ga", "타 시·도 가급지"),
                    ("other_na", "타 시·도 나급지"),
                    ("other_da", "타 시·도 다급지"),
                    ("other_ra", "타 시·도 라급지"),
                    ("grade_ga", "1986~1997년 가급지"),
                    ("grade_na", "1986~1997년 나급지"),
                    ("grade_da", "1986~1997년 다급지"),
                    ("grade_ra", "1986~1997년 라급지"),
                    ("old_gap", "1985년까지 갑급지"),
                    ("old_eul", "1985년까지 을급지"),
                    ("old_byeong", "1985년까지 병급지"),
                ],
            ),
        },
        "rate_guide": {
            "title": "도서·벽지 급지별 평정표",
            "subtitle": "근무 시기에 맞는 배점을 적용합니다.",
            "tables": [
                table(["급지", "근무기간", "월", "일"], [
                    ["A급지", "1998.1.1. ~ 2011.12.31.", "0.050", "0.0017"],
                    ["A급지", "2012.1.1. ~ 2013.2.28.", "0.035", "0.0012"],
                    ["A급지", "2013.3.1. ~ 2021.2.28.", "0.025", "0.0008"],
                    ["A급지", "2021.3.1.부터", "0.017", "0.00054"],
                    ["B급지", "1998.1.1. ~ 2011.12.31.", "0.040", "0.0013"],
                    ["B급지", "2012.1.1. ~ 2013.2.28.", "0.030", "0.0010"],
                    ["B급지", "2013.3.1. ~ 2021.2.28.", "0.022", "0.0007"],
                    ["B급지", "2021.3.1.부터", "0.015", "0.00048"],
                    ["C급지", "1998.1.1. ~ 2011.12.31.", "0.035", "0.0012"],
                    ["C급지", "2012.1.1. ~ 2013.2.28.", "0.025", "0.0008"],
                    ["C급지", "2013.3.1. ~ 2021.2.28.", "0.017", "0.0005"],
                    ["C급지", "2021.3.1.부터", "0.011", "0.00035"],
                    ["D급지", "1998.1.1. ~ 2011.12.31.", "0.030", "0.0010"],
                    ["D급지", "2012.1.1. ~ 2013.2.28.", "0.020", "0.0007"],
                    ["D급지", "2013.3.1. ~ 2021.2.28.", "0.014", "0.0004"],
                    ["D급지", "2021.3.1.부터", "0.009", "0.00029"],
                    ["E급지", "1998.1.1. ~ 2011.5.31.", "0.025", "0.0008"],
                ], "제주 도서·벽지"),
                table(["급지", "근무기간", "월", "일"], [
                    ["가급지", "1998.1.1. ~ 2013.2.28.", "0.042", "0.0014"],
                    ["가급지", "2013.3.1. ~ 2021.2.28.", "0.025", "0.0008"],
                    ["가급지", "2021.3.1.부터", "0.017", "0.00054"],
                    ["나급지", "1998.1.1. ~ 2013.2.28.", "0.034", "0.0011"],
                    ["나급지", "2013.3.1. ~ 2021.2.28.", "0.022", "0.0007"],
                    ["나급지", "2021.3.1.부터", "0.015", "0.00048"],
                    ["다급지", "1998.1.1. ~ 2013.2.28.", "0.025", "0.0008"],
                    ["다급지", "2013.3.1. ~ 2021.2.28.", "0.017", "0.0005"],
                    ["다급지", "2021.3.1.부터", "0.011", "0.00035"],
                    ["라급지", "1998.1.1. ~ 2013.2.28.", "0.017", "0.0005"],
                    ["라급지", "2013.3.1. ~ 2021.2.28.", "0.014", "0.0004"],
                    ["라급지", "2021.3.1.부터", "0.009", "0.00029"],
                ], "타 시·도 도서·벽지"),
                table(["급지", "근무기간", "월", "일"], [
                    ["갑급지", "1985.12.31.까지", "0.084", "0.0028"],
                    ["을급지", "1985.12.31.까지", "0.059", "0.0019"],
                    ["병급지", "1985.12.31.까지", "0.034", "0.0011"],
                    ["가급지", "1986.1.1. ~ 1997.12.31.", "0.126", "0.0042"],
                    ["나급지", "1986.1.1. ~ 1997.12.31.", "0.084", "0.0028"],
                    ["다급지", "1986.1.1. ~ 1997.12.31.", "0.059", "0.0019"],
                    ["라급지", "1986.1.1. ~ 1997.12.31.", "0.034", "0.0011"],
                ], "1997.12.31.까지의 경력"),
            ],
            "footnotes": ["한센병·특수교육 근무경력과 합하여 최대 2점"],
        },
        "notes": [
            "1967.4.1. 이후 도서·벽지로 지정된 기간의 경력만 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "도서지역 구분 선발 교사는 의무근무기간 8년 가운데 최대 2년까지만 입력하세요.",
            "2013.2.28.까지 1.75점보다 많은 점수를 받은 경우의 인정 범위는 교육청에 확인하세요. 이 화면은 1.75점까지만 계산합니다.",
            "한센병 환자 자녀 학교(학급), 특수학교·특수학급 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeju_special_education",
        "category": "regional_bonus",
        "name": "4. 한센병·특수교육 근무경력",
        "max_score": Decimal("0.75"),
        "scope": "regional",
        "formula": "시기와 구분별 월·일 점수 합계(최대 0.75점). 3번과 합하여 최대 2점",
        "description": "한센병 환자 자녀 학교(학급), 특수학교, 특수학급, 통합교육 학급, 특수교육지원센터에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                help_text="시기별 배점은 자동으로 나누어 계산합니다.",
                choices=[
                    ("hansen", "한센병 환자 자녀 학교(학급)"),
                    ("special_school", "특수학교"),
                    ("special_class", "특수학급 담당"),
                    ("inclusive", "통합교육 학급 담당"),
                    ("support_center", "특수교육지원센터"),
                ],
            ),
        },
        "rate_guide": {
            "title": "한센병·특수교육 평정표",
            "subtitle": "근무 시기에 맞는 배점을 적용합니다.",
            "tables": [
                table(["구분", "근무기간", "월", "일"], [
                    ["한센병", "2011.12.31.까지", "0.0210", "0.00070"],
                    ["한센병", "2012.1.1. ~ 2013.2.28.", "0.0120", "0.00040"],
                    ["한센병", "2013.3.1.부터", "0.0067", "0.00022"],
                    ["특수학교", "2011.12.31.까지", "0.0210", "0.00070"],
                    ["특수학교", "2012.1.1. ~ 2013.2.28.", "0.0120", "0.00040"],
                    ["특수학교", "2013.3.1. ~ 2016.2.29.", "0.0067", "0.00022"],
                    ["특수학급", "1994.9.21.까지", "0.0210", "0.00070"],
                    ["특수학급·통합교육 학급", "1994.9.22. ~ 2011.12.31.", "0.0105", "0.00035"],
                    ["특수학급·통합교육 학급", "2012.1.1. ~ 2013.2.28.", "0.0090", "0.00030"],
                    ["특수학급·통합교육 학급", "2013.3.1. ~ 2016.2.29.", "0.0042", "0.00014"],
                    ["특수교육지원센터", "2011.12.31.까지", "0.0105", "0.00035"],
                    ["특수교육지원센터", "2012.1.1. ~ 2013.2.28.", "0.0090", "0.00030"],
                    ["특수교육지원센터", "2013.3.1.부터", "0.0120", "0.00040"],
                ]),
            ],
            "footnotes": ["1994.9.22. 당시 이미 특수학급을 담당하고 있었다면 1995.2.28.까지 월 0.021점을 적용"],
        },
        "notes": [
            "특수학교, 특수학급, 통합교육 학급 경력은 2016.2.29.까지만 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1994.9.22. 전부터 이어서 특수학급을 담당했다면 기간을 나누지 말고 한 번에 입력하세요.",
            "특수학교와 한센병 환자 자녀 학교(학급) 경력이 겹치거나 보직교사, 도서·벽지 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeju_designated_school",
        "category": "regional_bonus",
        "name": "5. 교육감 지정 연구학교 근무경력",
        "max_score": RESEARCH_SCHOOL_COMBINED_CAP,
        "scope": "regional",
        "formula": "월 0.01점 + 일 0.0003점. 공통가산점 연구학교와 합하여 최대 1.25점",
        "score_note": "현재 점수는 공통가산점의 연구학교 근무경력과 합산한 1.25점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "교육감이 지정한 연구학교에서 근무한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "1974.7.1. 이후 경력만 인정합니다.",
            "제주형 자율학교(i-좋은학교) 근무경력은 2017.2.28.까지 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeju_activity",
        "category": "regional_bonus",
        "name": "6. 교육활동 경력과 실적",
        "max_score": Decimal("1.25"),
        "scope": "regional",
        "formula": "구분별 월·일 점수를 구분별 상한까지 계산하고 모두 합하여 최대 1.25점",
        "score_note": "현재 점수는 구분별 상한과 전체 1.25점 상한을 적용한 값입니다. 각 기록점수는 상한 적용 전의 값입니다.",
        "description": "교육실습 협력학교, 영재교육, 장학자료 개발 등 아래 표의 경력을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "경력 구분",
                required=True,
                input_type="select",
                help_text="아래 표에서 인정 기간과 상한을 확인하세요.",
                choices=[
                    ("practice_partner", "교육실습 협력학교"),
                    ("practice_substitute", "교육실습 대용학교"),
                    ("concurrent", "초·중등학교 겸임교사"),
                    ("gifted", "영재교육 담당교사(강사)"),
                    ("supervision_material", "장학자료개발 유공교원"),
                    ("hospital_school", "병원학교 업무담당·수업지원교사"),
                    ("class_support", "수업전념 학년제 수업지원교사"),
                    ("best_english", "베스트영어교사"),
                    ("fixed_term_researcher", "임기제 교육연구사"),
                ],
            ),
        },
        "rate_guide": {
            "title": "교육활동 경력 평정표",
            "subtitle": "구분별 상한은 자동으로 적용합니다.",
            "tables": [
                table(["구분", "근무기간", "상한", "월", "일"], [
                    ["교육실습 협력학교", "2003.5.1.부터", "1.25", "0.010", "0.0003"],
                    ["교육실습 대용학교", "2003.3.1.부터", "1.25", "0.010", "0.0003"],
                    ["초·중등학교 겸임교사", "2001.3.1.부터", "1.25", "0.010", "0.0003"],
                    ["영재교육 담당교사(강사)", "2002.3.1.부터", "0.75", "0.010", "0.0003"],
                    ["장학자료개발 유공교원", "2002.3.1.부터", "1.25", "0.010", "0.0003"],
                    ["병원학교", "2011.3.1.부터", "1.25", "0.010", "0.0003"],
                    ["수업지원교사", "2016.9.1.부터", "0.75", "0.010", "0.0003"],
                    ["베스트영어교사", "2017.3.1.부터", "0.75", "0.010", "0.0003"],
                    ["임기제 교육연구사", "2025.3.1.부터", "0.96", "0.040", "0.0013"],
                ]),
            ],
            "footnotes": ["2012.1.1.부터 교육실습 협력학교는 한 학년도에 6개월(0.06점)까지만 인정"],
        },
        "notes": [
            "장학자료개발은 인정받은 기간을 한 학년도 안에서 1년 이내로 입력합니다. 1년이면 0.12점입니다.",
            "고등학교 3학년 진학지도교사와 중등 담임교사 경력은 초등에 해당하지 않아 넣지 않았습니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "위 경력이 서로 겹치는 기간은 유리한 하나만 입력하세요.",
            "2021.2.28.까지의 청소년단체 지도교사와 2011.6.1.~2016.2.29.의 사이버학습 학급운영 유공교사 경력은 배점이 요령에 적혀 있지 않아 계산하지 않습니다. 해당하는 점수가 있으면 교육청에 확인하세요.",
            "2012.1.1. 전에 영재교육 점수를 0.75점보다 많이 받은 경우의 인정 범위는 교육청에 확인하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "jeju_children",
        "category": "regional_bonus",
        "name": "7. 세 자녀 이상을 둔 교육공무원",
        "max_score": Decimal("0.006"),
        "scope": "regional",
        "formula": "세 자녀 0.002점, 네 자녀 0.004점, 다섯 자녀 이상 0.006점",
        "description": "입양자녀를 포함하여 세 자녀 이상을 둔 경우에 기록합니다.",
        "selection_guide": "기록이 여러 개이면 점수가 가장 높은 하나만 반영합니다.",
        "fields": {
            "variant": field(
                "자녀 수",
                required=True,
                input_type="select",
                choices=[
                    ("three", "세 자녀"),
                    ("four", "네 자녀"),
                    ("five_or_more", "다섯 자녀 이상"),
                ],
            ),
        },
    },
]

ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
CATEGORY_BY_CODE = {category["code"]: category for category in CATEGORIES}
for item in ITEMS:
    item.update(rule_region="jeju", rule_year=CURRENT_RULE_YEAR, manual_label=MANUAL_LABEL)
    if "rate_guide" in item:
        item["rate_guide"]["after"] = "variant" if "variant" in item["fields"] else "end_date"
for category in CATEGORIES:
    category["items"] = [item for item in ITEMS if item["category"] == category["code"]]
