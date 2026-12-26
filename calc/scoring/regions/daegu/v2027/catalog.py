"""Daegu 2027 input definitions, rate tables and category/item limits.

Besides the input fields, an item may hold data for calc/new/region_score_item.html:
``selection_guide`` (which records are counted), ``score_note`` (how the item score
is adjusted), ``rate_guide`` (tables shown under the 구분 field) and
``manual_checks`` (rules shown on screen but not calculated automatically).
"""
from decimal import Decimal
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, JOB_TRAINING_START, MANUAL_LABEL,
    RESEARCH_SCHOOL_COMBINED_CAP, RURAL_ZONE_COMBINED_CAP, SPECIAL_CAREER_COMBINED_CAP,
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
        "name": "대구 선택가산점",
        "short_name": "선택가산점",
        "max_score": Decimal("9.99"),
        "description": "대구 초등교사에게 적용되는 선택가산점을 기록합니다.",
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
TRANSFER_CHECK = "다른 시·도에서 전입했다면 전입 전의 경력은 이 항목에서 인정하지 않으므로 제외하세요."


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
            "이전 대구 화면에 입력한 교감 자격연수 성적은 기준이 달라 이어서 계산하지 않습니다. 1급 정교사 자격연수 성적을 새로 입력해주세요.",
        ],
        "manual_checks": [
            "전문상담교사 또는 1급 정교사 자격 취득 후의 사서교사 자격연수 성적으로 대신할 수 있습니다. 하나만 입력하세요.",
            "교육대학원 등의 석사학위로 1급 정교사 자격을 취득했다면 그 성적을 사용할 수 있습니다. 이때 그 학위는 연구실적에 다시 쓸 수 없습니다. 1급 정교사 자격을 취득한 뒤에 받은 석사학위 성적으로는 대신할 수 없습니다.",
            "자격연수 성적이 없으면 만점의 80%로 평정하므로 80점을 입력하세요.",
            "하나의 자격연수를 나누어 이수하여 성적이 둘 이상이면 평균을 계산해 입력하세요. 한쪽 성적만 확인되면 그 성적을 입력하세요.",
            "학점으로 받은 성적은 A학점 이상 90점, B학점 이상 85점, D학점 이상 80점으로 입력하세요. 등급과 점수가 함께 적혀 있으면 등급을 기준으로 입력하세요.",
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
            "평어로 받은 성적은 최상위 등급 90점, 그다음 등급 85점으로 입력하세요. 셋째 등급 이하는 환산성적이 80점이므로 79점으로 입력하면 맞게 계산됩니다. 평어와 점수가 함께 적혀 있으면 평어를 기준으로 입력하세요.",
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
            "대한민국미술전람회 입상실적은 1991.9.20.까지의 실적만 인정합니다.",
        ],
    },
    {
        "code": "common_research_school",
        "category": "common_bonus",
        "name": "연구학교 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "월 0.018점 + 일 0.0006점(최대 1점). 선택가산점 7번과 합하여 최대 1.7점",
        "description": "교육부 지정 연구·시범·실험학교에서 근무한 기간을 기록합니다.",
        "fields": period_fields("연구학교명"),
        "notes": ["기간제교원으로 근무한 경력도 가산점 대상에 포함합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요. 공통가산점과 선택가산점의 경력이 겹치면 공통가산점에 입력합니다.",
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
        "notes": [
            "1998.1.1. 이후에 이수한 직무연수의 학점을 입력합니다.",
        ],
        "manual_checks": [
            "직무연수성적에 사용한 연수는 여기에 다시 입력할 수 없습니다.",
            "2015년까지는 1월부터 12월까지, 2016학년도는 2016.1.1.~2017.2.28., 그 뒤에는 3월부터 다음 해 2월까지를 한 학년도로 봅니다.",
            "2013.12.31.까지 개설된 연수는 기간이 겹치면 일부만 인정될 수 있습니다.",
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
        "code": "daegu_head",
        "category": "regional_bonus",
        "name": "1. 보직교사·늘봄지원실장 근무경력",
        "max_score": Decimal("1.17"),
        "scope": "regional",
        "formula": "월 0.015점 + 일 0.0005점(최대 1.17점)",
        "description": "1급 정교사로서 보직교사를 맡았거나 늘봄지원실장으로 근무한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            "두 경력을 합하여 최대 1.17점까지 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "보직교사는 1급 정교사 자격증을 받은 다음 날부터의 경력만 입력하세요.",
            "한센병 환자 자녀 학급, 특수학급, 교육행정기관 파견·순회교사, 청소년단체 지도, 학교 교육력 제고, 6학년 담임교사 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            "늘봄지원실장은 도서·벽지 경력과 겹치면 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_specialist",
        "category": "regional_bonus",
        "name": "2. 장학사·교육연구사 근무경력",
        "max_score": Decimal("0.84"),
        "scope": "regional",
        "formula": "월 0.015점 + 일 0.0005점(최대 0.84점)",
        "description": "장학사 또는 교육연구사로 근무한 기간을 기록합니다.",
        "fields": period_fields("기관명"),
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "늘봄지원실장으로 근무한 기간은 1번에 입력하세요.",
            "도서·벽지 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_island_remote",
        "category": "regional_bonus",
        "name": "3. 도서·벽지 근무경력",
        "max_score": Decimal("1.2"),
        "scope": "regional",
        "formula": "급지별 월·일 점수 합계(최대 1.2점). 1997.12.31.까지의 경력만 인정",
        "description": "도서·벽지에 있는 교육기관이나 교육행정기관에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분과 급지",
                required=True,
                input_type="select",
                help_text="근무 당시의 급지를 선택하세요. 급지가 바뀌었다면 기간을 나누어 입력하세요.",
                choices=[
                    ("grade_ga", "도서·벽지 가 지역"),
                    ("grade_na", "도서·벽지 나 지역"),
                    ("grade_da", "도서·벽지 다 지역"),
                    ("grade_ra", "도서·벽지 라 지역"),
                    ("center_ga", "대구교육해양수련원 · 가 지역"),
                    ("center_na", "대구교육해양수련원 · 나 지역"),
                    ("center_da", "대구교육해양수련원 · 다 지역"),
                    ("center_ra", "대구교육해양수련원 · 라 지역"),
                ],
            ),
        },
        "rate_guide": {
            "title": "도서·벽지 급지별 평정표",
            "subtitle": "도서·벽지로 지정된 기간의 경력만 인정합니다.",
            "tables": [
                table(["급지", "월", "일"], [
                    ["가 지역", "0.0250", "0.00083"],
                    ["나 지역", "0.0205", "0.00068"],
                    ["다 지역", "0.0150", "0.00050"],
                    ["라 지역", "0.0102", "0.00034"],
                ]),
                table(["종전 구분", "현재 구분"], [
                    ["갑지 중 교육부 장관 지정", "가 지역"],
                    ["갑지", "나 지역"],
                    ["을지", "다 지역"],
                    ["병지", "라 지역"],
                ], "예전 급지 바꾸기"),
            ],
            "footnotes": ["대구교육해양수련원 근무경력은 2007.9.1.부터 인정"],
        },
        "notes": [
            "1967.4.1. 이후 경력만 인정합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "장학사·교육연구사, 늘봄지원실장, 한센병 환자 자녀 학교(학급), 농어촌교육진흥지역, 교육특구, 특수학교·학급, 교육행정기관 파견·순회교사 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_hansen_school",
        "category": "regional_bonus",
        "name": "4. 한센병 환자 자녀 학교(학급) 근무경력",
        "max_score": Decimal("0.65"),
        "scope": "regional",
        "formula": "월 0.01점 + 일 0.00033점(최대 0.65점)",
        "description": "한센병 환자 자녀 학교에서 근무하거나 학급을 담당한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "도서·벽지, 농어촌교육진흥지역, 교육특구, 특수학교·학급, 교육행정기관 파견·순회교사, 미래학교 경력과 겹치거나 학급 담당이 보직교사 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_rural",
        "category": "regional_bonus",
        "name": "5-1. 농어촌교육진흥지역 학교 근무경력",
        "max_score": Decimal("1.46"),
        "scope": "regional",
        "formula": "시기와 급지별 월·일 점수 합계(최대 1.46점). 5-2번과 합하여 최대 1.7점",
        "description": "달성군과 군위군의 지정 학교에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 시기와 급지",
                required=True,
                input_type="select",
                help_text="인사구역에 따른 급지를 선택하세요. 시기나 급지가 바뀌었다면 기간을 나누어 입력하세요.",
                choices=[
                    ("until_2008", "2008.12.31.까지 · 가 지역"),
                    ("grade_ga", "2009.1.1.부터 · 가 지역"),
                    ("grade_na", "2009.1.1.부터 · 나 지역"),
                    ("grade_da", "2009.1.1.부터 · 다 지역"),
                    ("grade_ra", "2009.1.1.부터 · 라 지역"),
                ],
            ),
        },
        "rate_guide": {
            "title": "농어촌교육진흥지역 평정표",
            "subtitle": "지정된 기간의 경력만 인정합니다.",
            "tables": [
                table(["급지", "근무기간", "월", "일"], [
                    ["가 지역", "1996.1.1. ~ 2008.12.31.", "0.016", "0.00053"],
                    ["가 지역", "2009.1.1.부터", "0.016", "0.00053"],
                    ["나 지역", "2009.1.1.부터", "0.022", "0.00073"],
                    ["다 지역", "2009.1.1.부터", "0.028", "0.00093"],
                    ["라 지역", "2009.1.1.부터", "0.034", "0.00113"],
                ]),
            ],
            "footnotes": ["군위군 학교는 2023.7.1.부터 인정"],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1997.12.31.까지는 지정학교가 있는 지역에 주민등록을 둔 기간만 입력하세요.",
            "급지는 달성·군위교육지원청의 연도별 인사구역을 따릅니다. 근무 중 급지가 바뀌면 유리한 급지를 적용할 수 있으니 교육지원청에 확인하세요.",
            "다른 시·도의 농어촌학교 경력은 인정하지 않습니다.",
            "도서·벽지, 한센병 환자 자녀 학교(학급), 특수학교·학급, 교육행정기관 파견·순회교사 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_special_zone",
        "category": "regional_bonus",
        "name": "5-2. 교육감 지정 교육특구 근무경력",
        "max_score": Decimal("1.46"),
        "scope": "regional",
        "formula": "시기와 급지별 월·일 점수 합계(최대 1.46점). 5-1번과 합하여 최대 1.7점",
        "score_note": "현재 점수는 농어촌교육진흥지역과 합한 1.7점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "교육감이 지정한 교육특구 지역의 학교에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 시기와 급지",
                required=True,
                input_type="select",
                help_text="인사구역에 따른 급지를 선택하세요. 시기나 급지가 바뀌었다면 기간을 나누어 입력하세요.",
                choices=[
                    ("until_2002", "2002년 · 가 지역"),
                    ("until_2008", "2003~2008년 · 다 지역"),
                    ("grade_ga", "2009.1.1.부터 · 가 지역"),
                    ("grade_na", "2009.1.1.부터 · 나 지역"),
                    ("grade_da", "2009.1.1.부터 · 다 지역"),
                    ("grade_ra", "2009.1.1.부터 · 라 지역"),
                ],
            ),
        },
        "rate_guide": {
            "title": "교육특구 평정표",
            "subtitle": "지정된 기간의 경력만 인정합니다.",
            "tables": [
                table(["급지", "근무기간", "월", "일"], [
                    ["가 지역", "2002.1.1. ~ 2002.12.31.", "0.007", "0.00023"],
                    ["다 지역", "2003.1.1. ~ 2008.12.31.", "0.011", "0.00036"],
                    ["가 지역", "2009.1.1.부터", "0.007", "0.00023"],
                    ["나 지역", "2009.1.1.부터", "0.009", "0.00030"],
                    ["다 지역", "2009.1.1.부터", "0.011", "0.00036"],
                    ["라 지역", "2009.1.1.부터", "0.013", "0.00043"],
                ]),
            ],
            "footnotes": ["2012.2.29.까지의 경력은 최대 0.84점", "2016.2.29.까지의 경력은 최대 1.26점"],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "지정이 취소되거나 3년 동안만 지정된 학교가 있으니 근무 당시의 지정 여부를 확인하세요.",
            "도서·벽지, 한센병 환자 자녀 학교(학급), 특수학교·학급, 교육행정기관 파견·순회교사 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            TRANSFER_CHECK,
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_special_education",
        "category": "regional_bonus",
        "name": "6. 특수학교·특수학급 근무경력",
        "max_score": Decimal("0.84"),
        "scope": "regional",
        "formula": "구분별 월·일 점수 합계(최대 0.84점). 2004.3.1.까지의 경력만 인정",
        "description": "특수학교에서 근무하거나 특수학급을 담당한 기간을 기록합니다.",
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
            "subtitle": "2004.3.2.에 폐지되어 그 전의 경력만 인정합니다.",
            "tables": [
                table(["구분", "월", "일"], [
                    ["특수학교", "0.0150", "0.00050"],
                    ["특수학급", "0.0075", "0.00025"],
                ]),
            ],
        },
        "manual_checks": [
            "도서·벽지, 한센병 환자 자녀 학교(학급), 농어촌교육진흥지역, 교육특구, 교육행정기관 파견·순회교사 경력과 겹치거나 특수학급이 보직교사 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_designated_school",
        "category": "regional_bonus",
        "name": "7. 교육감 지정 연구학교·교육실습학교 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "구분별 월·일 점수 합계(최대 1점). 공통가산점 연구학교와 합하여 최대 1.7점",
        "score_note": "현재 점수는 공통가산점의 연구학교 근무경력과 합산한 1.7점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "교육감 지정 연구학교, 교육실습 대용학교, 교육실습 협력학교에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[
                    ("research", "교육감 지정 연구학교"),
                    ("practice_substitute", "교육실습 대용학교"),
                    ("practice_partner", "교육실습 협력학교"),
                ],
            ),
        },
        "rate_guide": {
            "title": "연구학교·교육실습학교 평정표",
            "subtitle": "인정받은 기간의 경력만 계산합니다.",
            "tables": [
                table(["구분", "근무기간", "월", "일"], [
                    ["교육감 지정 연구학교", "인정받은 기간", "0.007", "0.00023"],
                    ["교육실습 대용학교", "2003.3.1.부터", "0.010", "0.00033"],
                    ["교육실습 협력학교", "2004.3.1.부터", "0.010", "0.00033"],
                ]),
            ],
            "footnotes": ["교육실습 협력학교는 1년에 최대 0.04점", "2012.2.29.까지의 경력은 최대 0.84점"],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "연구학교는 유공교원으로 인정받은 기간만 입력하세요.",
            "세 구분이 서로 겹치거나 교육복지우선지원사업학교, 농어촌전원학교, 미래학교 경력과 겹치는 기간은 유리한 하나만 입력하세요. 연구학교는 교육행정기관 파견·순회교사 경력과도 겹쳐 인정하지 않습니다.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_certificate",
        "category": "regional_bonus",
        "name": "8. 국가기술자격증·정보소양인증",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "가장 유리한 자격 하나 0.5점·0.34점·0.17점",
        "description": "정보화 관련 국가기술자격증이나 대구시교육청의 정보소양인증을 기록합니다.",
        "selection_guide": "자격이 여러 개이면 점수가 가장 높은 하나만 반영합니다.",
        "fields": {
            "label": field("자격증명", required=True),
            "event_date": field("취득일", input_type="date"),
            "variant": field(
                "자격 등급",
                required=True,
                input_type="select",
                choices=[
                    ("level_1", "1급"),
                    ("level_2", "2급"),
                    ("level_3", "3급"),
                ],
            ),
        },
        "rate_guide": {
            "title": "자격 등급별 평정표",
            "subtitle": "정보화 관련 자격증은 담당 과목과 관계없이 인정합니다.",
            "tables": [
                table(["등급", "점수"], [
                    ["1급", "0.50"],
                    ["2급", "0.34"],
                    ["3급", "0.17"],
                ]),
            ],
            "footnotes": ["2012.1.1. 이후 취득한 워드프로세서와 정보소양인증 810점 이상은 1급"],
        },
        "manual_checks": [
            "요령에 자격증별 등급표가 없습니다. 기사·산업기사·기능사처럼 급수가 적혀 있지 않은 자격증은 교육청에 등급을 확인하세요.",
            "정보화 관련이 아닌 자격증은 관련 과목의 수업을 직접 담당하는 경우에만 입력하세요.",
        ],
    },
    {
        "code": "daegu_dispatch",
        "category": "regional_bonus",
        "name": "9. 교육행정기관 파견·순회교사 근무경력",
        "max_score": Decimal("0.54"),
        "scope": "regional",
        "formula": "월 0.015점 + 일 0.0005점(최대 0.54점). 2012.2.29.까지의 경력은 최대 0.5점",
        "description": "교육행정기관이나 교육연구기관에 파견되었거나 순회교사로 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                help_text="구분마다 인정하기 시작한 날이 다릅니다.",
                choices=[
                    ("dispatch", "교육행정·연구기관 파견(발명교실 전담 포함)"),
                    ("itinerant", "교육기관 순회교사"),
                    ("special_center", "세명학교 부설 특수교육지원센터·병원학교"),
                    ("wee", "Wee센터"),
                ],
            ),
        },
        "rate_guide": {
            "title": "파견·순회교사 평정표",
            "subtitle": "인정 기간 안의 경력만 계산합니다.",
            "tables": [
                table(["구분", "인정 시작일", "월", "일"], [
                    ["교육행정·연구기관 파견", "2002.1.1.", "0.015", "0.0005"],
                    ["교육기관 순회교사", "2003.1.1.", "0.015", "0.0005"],
                    ["특수교육지원센터·병원학교", "2015.9.1.", "0.015", "0.0005"],
                    ["Wee센터", "2019.9.1.", "0.015", "0.0005"],
                ]),
            ],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "보직교사, 도서·벽지, 한센병 환자 자녀 학교(학급), 농어촌교육진흥지역, 특수학교·학급, 연구학교, 교육특구, 교육복지우선지원사업학교, 농어촌전원학교, 미래학교, 거점학교 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            TRANSFER_CHECK,
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_special_career",
        "category": "regional_bonus",
        "name": "10-1. 별정 경력",
        "max_score": SPECIAL_CAREER_COMBINED_CAP,
        "scope": "regional",
        "formula": "구분별 월·일 점수를 구분별 상한까지 계산하고 10-2번과 모두 합하여 최대 1.55점",
        "score_note": "현재 점수는 구분별 상한과 전체 1.55점 상한을 적용한 값입니다. 각 기록점수는 상한 적용 전의 값입니다.",
        "description": "교육복지우선지원사업학교, 학교 교육력 제고, 6학년 담임교사 등 아래 표의 경력을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "경력 구분",
                required=True,
                input_type="select",
                help_text="아래 표에서 인정 기간과 상한을 확인하세요.",
                choices=[
                    ("welfare_school", "교육복지우선지원사업학교"),
                    ("school_improvement", "학교 교육력 제고"),
                    ("rural_whole_school", "농어촌전원학교"),
                    ("grade_6_homeroom", "6학년 담임교사"),
                    ("youth", "청소년단체 활동 지도"),
                    ("future_school", "미래학교(구 행복학교)"),
                    ("long_service", "장기근무(20년 초과 경력)"),
                    ("hub_school", "거점학교"),
                ],
            ),
        },
        "rate_guide": {
            "title": "별정 경력 평정표",
            "subtitle": "시기별 배점과 구분별 상한은 자동으로 적용합니다.",
            "tables": [
                table(["구분", "근무기간", "상한", "월", "일"], [
                    ["교육복지 우선지원 사업학교", "2009.1.1.부터", "0.50", "0.005", "0.00016"],
                    ["학교 교육력 제고", "2012.3.1. ~ 2016.2.29.", "0.30", "0.005", "0.00016"],
                    ["학교 교육력 제고", "2016.3.1.부터", "0.30", "0.007", "0.00023"],
                    ["농어촌전원학교", "2012.3.1. ~ 2019.2.28.", "0.25", "0.003", "0.0001"],
                    ["6학년 담임교사", "2012.3.1.부터", "0.25", "0.003", "0.0001"],
                    ["청소년단체 활동 지도", "2005.3.1.부터", "0.15", "0.002", "0.00006"],
                    ["미래학교", "2015.9.1.부터", "0.50", "0.005", "0.00016"],
                    ["장기근무", "20년을 넘는 경력", "0.30", "0.005", "0.00016"],
                    ["거점학교", "2025.3.1.부터", "0.15", "0.003", "0.0001"],
                ]),
            ],
        },
        "notes": [
            "장기근무는 경력평정에 쓴 기본경력 15년과 초과경력 5년을 뺀 나머지 근무 기간을 입력합니다.",
            "거점학교는 군위초등학교와 병설유치원 근무경력만 해당합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "장기근무 기간이 경력평정에 입력한 기간과 겹치지 않는지 확인하세요.",
            "학교 교육력 제고는 학교장이 추천하는 등 가산점 대상자로 선정된 기간만 입력하세요. 농어촌교육진흥지역이나 교육특구 학교에서는 2017.3.1.부터 인정하며 그 지역의 근무경력과 하나만 선택합니다.",
            "보직교사, 학교 교육력 제고, 6학년 담임교사, 청소년단체 지도 경력은 서로 겹치면 유리한 하나만 입력하세요.",
            "연구학교, 교육실습학교, 파견·순회교사, 교육복지우선지원사업학교, 농어촌전원학교, 미래학교 경력도 서로 겹치면 유리한 하나만 입력하세요.",
            TRANSFER_CHECK,
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "daegu_activity_award",
        "category": "regional_bonus",
        "name": "10-2. 교육활동 우수",
        "max_score": Decimal("0.15"),
        "scope": "regional",
        "formula": "연 0.024점(최대 0.15점). 10-1번과 합하여 최대 1.55점",
        "score_note": "현재 점수는 별정 경력과 합한 1.55점 상한을 적용한 값입니다. 각 기록점수는 상한 적용 전의 값입니다.",
        "description": "전국소년체전 출전 지도, 학교스포츠클럽 전국대회 입상 지도, 교육감 주최 대회 지도교사상 등의 실적을 학년도별로 기록합니다.",
        "fields": {
            "institution": field("학교명", required=True),
            "year": field("학년도", required=True, input_type="number", min=2014, max=ASSESSMENT_SCHOOL_YEAR, step=1),
        },
        "notes": [
            "2014.3.1. 이후 실적만 인정하며 한 학년도에 0.024점만 반영합니다.",
        ],
        "manual_checks": [
            "전국소년체전 출전 지도 실적을 연구실적으로 입력했다면 여기에는 입력하지 마세요.",
            "미래학교 경력과 겹치면 유리한 하나만 입력하세요.",
            TRANSFER_CHECK,
        ],
    },
]

ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
CATEGORY_BY_CODE = {category["code"]: category for category in CATEGORIES}
for item in ITEMS:
    item.update(rule_region="daegu", rule_year=CURRENT_RULE_YEAR, manual_label=MANUAL_LABEL)
    if "rate_guide" in item:
        item["rate_guide"]["after"] = "variant" if "variant" in item["fields"] else "end_date"
for category in CATEGORIES:
    category["items"] = [item for item in ITEMS if item["category"] == category["code"]]
