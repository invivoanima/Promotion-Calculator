"""Busan 2027 input definitions, rate tables and category/item limits.

Besides the input fields, an item may hold data for calc/new/region_score_item.html:
``selection_guide`` (which records are counted), ``score_note`` (how the item score
is adjusted), ``rate_guide`` (tables shown under the 구분 field) and
``manual_checks`` (rules shown on screen but not calculated automatically).
"""
from decimal import Decimal
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, JOB_TRAINING_START, MANUAL_LABEL,
    FORMER_TRAINING_CREDIT_ANNUAL_CAP, RESEARCH_SCHOOL_COMBINED_CAP,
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
        "name": "부산 선택가산점",
        "short_name": "선택가산점",
        "max_score": Decimal("10"),
        "description": "부산 초등교사에게 적용되는 선택가산점을 기록합니다.",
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
ABSENCE_CHECK = "휴직, 직위해제, 정직 기간은 제외하고 입력하세요."
THREE_YEAR_CHECK = "한 학교에서 계속 근무한 기간은 3년까지만 입력하세요. 3년을 넘은 기간이 2010.2.28. 이전이면 모두 입력할 수 있습니다."
RESEARCH_OVERLAP_CHECK = "공통가산점 연구학교와 선택가산점 7~11번, 17번, 20번 경력이 서로 겹치면 유리한 하나만 입력하세요."
LOCATION_OVERLAP_CHECK = "도서·벽지, 농어촌·교육력 제고 학교, 특수교육·한센병 관련 경력이 서로 겹치면 유리한 하나만 입력하세요."
LOCATION_SCORE_NOTE = "현재 점수는 1번, 2번, 5번, 15번의 시기별 합산 상한을 적용한 값입니다. 각 기록점수는 상한 적용 전의 값입니다."
RESEARCH_SCORE_NOTE = "현재 점수는 공통가산점 연구학교와 7~11번, 17번, 20번을 합한 1.5점 상한을 적용한 값입니다. 각 기록점수는 상한 적용 전의 값입니다."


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
            "이전 부산 화면에 입력한 교감 자격연수 성적은 기준이 달라 이어서 계산하지 않습니다. 1급 정교사 자격연수 성적을 새로 입력해주세요.",
        ],
        "manual_checks": [
            "전문상담교사 또는 1급 정교사 자격 취득 후의 사서교사 자격연수 성적으로 대신할 수 있습니다. 하나만 입력하세요.",
            "교육대학원 등의 석사학위로 1급 정교사 자격을 취득했다면 그 성적을 사용할 수 있습니다. 이때 그 학위는 연구실적에 다시 쓸 수 없습니다. 1급 정교사 자격을 취득한 뒤에 받은 석사학위 성적으로는 대신할 수 없습니다.",
            "하나의 자격연수를 나누어 이수하여 성적이 둘 이상이면 평균을 계산해 입력하세요. 성적이 없는 회차는 빼고 평균을 냅니다.",
            "자격연수 성적이 없으면 만점의 80%로 평정하므로 80점을 입력하세요.",
            "학점으로 받은 성적은 A학점 이상 90점, B학점 이상 85점, D학점 이상 80점으로 입력하세요. 대학원과 방송통신대학 성적은 평어와 점수가 함께 있으면 평어를 기준으로 입력하세요.",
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
            "평어로 받은 성적은 최상위 등급 90점, 그다음 등급 85점으로 입력하세요. 셋째 등급 이하는 환산성적이 80점이므로 79점으로 입력하면 맞게 계산됩니다. 평어와 점수가 함께 적혀 있으면 점수를 입력하세요.",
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
        "formula": "월 0.018점 + 일 0.0006점(최대 1점). 선택가산점 7~11번, 17번, 20번과 합하여 최대 1.5점",
        "description": "교육부 지정 연구·시범·실험학교에서 근무한 기간을 기록합니다.",
        "fields": period_fields("연구학교명"),
        "notes": ["기간제교원으로 근무한 경력도 가산점 대상에 포함합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            RESEARCH_OVERLAP_CHECK,
            "도서·벽지나 농어촌·교육력 제고 학교 경력과 겹치는지도 확인하세요. 2012.3.1.부터는 유리한 하나만 인정할 수 있습니다.",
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
        "formula": f"15시간당 1학점, 1학점당 {TRAINING_CREDIT_RATE}점. 학년도별 최대 {TRAINING_CREDIT_ANNUAL_CAP}점(2003년까지 {FORMER_TRAINING_CREDIT_ANNUAL_CAP}점), 전체 최대 {TRAINING_CREDIT_TOTAL_CAP}점",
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
            "2004.2.29.까지 이수한 실적은 연 0.12점까지 인정합니다. 2004년 1~2월에 이수했다면 2003으로 입력하세요.",
            "2013.12.31.까지 이수한 연수는 기간이 겹치면 일부만 인정될 수 있습니다.",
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
        "code": "busan_island_remote",
        "category": "regional_bonus",
        "name": "1. 도서·벽지 근무경력",
        "max_score": Decimal("2"),
        "scope": "regional",
        "formula": "시기와 급지별 월·일 점수 합계. 최대 1점(2004.2.29.까지의 경력은 2점까지)",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "도서·벽지에 있는 교육기관이나 교육행정기관에서 근무한 기간과 급지를 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "급지",
                required=True,
                input_type="select",
                help_text="근무 당시의 급지를 선택하세요. 급지가 바뀌었다면 기간을 나누어 입력하세요.",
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
            "subtitle": "근무 시기에 맞는 배점을 자동으로 적용합니다.",
            "tables": [
                table(["급지", "근무기간", "월", "일"], [
                    ["가 지역", "1967.4.1. ~ 1997.12.31.", "0.063", "0.0021"],
                    ["나 지역", "1967.4.1. ~ 1997.12.31.", "0.051", "0.0017"],
                    ["다 지역", "1967.4.1. ~ 1997.12.31.", "0.038", "0.0012"],
                    ["라 지역", "1967.4.1. ~ 1997.12.31.", "0.025", "0.0008"],
                    ["가 지역", "1998.1.1. ~ 2001.12.31.", "0.042", "0.0014"],
                    ["나 지역", "1998.1.1. ~ 2001.12.31.", "0.034", "0.0011"],
                    ["다 지역", "1998.1.1. ~ 2001.12.31.", "0.025", "0.0008"],
                    ["라 지역", "1998.1.1. ~ 2001.12.31.", "0.017", "0.0005"],
                    ["가 지역", "2002.1.1. ~ 2004.2.29.", "0.042", "0.0014"],
                    ["나 지역", "2002.1.1. ~ 2004.2.29.", "0.034", "0.0011"],
                    ["다 지역", "2002.1.1. ~ 2004.2.29.", "0.030", "0.0010"],
                    ["라 지역", "2002.1.1. ~ 2004.2.29.", "0.022", "0.0007"],
                    ["가 지역", "2004.3.1. ~ 2015.2.28.", "0.032", "0.0010"],
                    ["나 지역", "2004.3.1. ~ 2015.2.28.", "0.027", "0.0009"],
                    ["다 지역", "2004.3.1. ~ 2015.2.28.", "0.022", "0.0007"],
                    ["라 지역", "2004.3.1. ~ 2015.2.28.", "0.017", "0.0005"],
                ]),
            ],
            "footnotes": ["2004.2.29.까지 1점을 넘게 받은 점수는 2점까지 그대로 인정"],
        },
        "notes": [
            "1967.4.1. 이후 도서·벽지로 지정된 기간의 경력만 인정합니다.",
            "천가초등학교의 2015.3.1. 이후 경력은 2번에 입력합니다.",
        ],
        "manual_checks": [
            THREE_YEAR_CHECK,
            "2015.3.1. 이후 다른 시·도의 도서·벽지 경력은 요령에 배점이 없습니다. 해당 경력이 있으면 교육청에 확인하세요.",
            "2004.3.1. 이후 다른 시·도에서 전입했다면 전입 전의 점수도 1점까지만 인정됩니다.",
            LOCATION_OVERLAP_CHECK,
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_rural",
        "category": "regional_bonus",
        "name": "2. 농어촌·교육력 제고 지정학교 근무경력",
        "max_score": Decimal("1.5"),
        "scope": "regional",
        "formula": "학교와 시기별 월·일 점수 합계. 최대 0.75점(2004.2.29.까지의 경력은 1.5점까지)",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "농어촌교육 진흥이나 교육력 제고를 위해 지정한 학교에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "지정학교 구분",
                required=True,
                input_type="select",
                help_text="아래 표에서 근무한 학교의 구분을 확인하세요.",
                choices=[
                    ("gijang", "기장군 농어촌학교"),
                    ("gangseo", "강서구 농어촌학교"),
                    ("cheonga_before_2015", "천가초 · 2015.2.28. 이전 전입"),
                    ("cheonga_since_2015", "천가초 · 2015.3.1. 이후 전입"),
                    ("raised_rate", "녹산·월내·월평·장안·좌천(해)·칠암 · 2019.3.1. 이후 전입"),
                    ("improvement", "교육력 제고 지정학교"),
                ],
            ),
        },
        "rate_guide": {
            "title": "농어촌·교육력 제고 지정학교 평정표",
            "subtitle": "근무 시기에 맞는 배점을 자동으로 적용합니다.",
            "tables": [
                table(["구분", "근무기간", "월", "일"], [
                    ["기장군", "1996.3.1. ~ 2004.2.29.", "0.015", "0.0005"],
                    ["기장군", "2004.3.1.부터", "0.010", "0.0003"],
                    ["강서구", "2002.1.1. ~ 2004.2.29.", "0.015", "0.0005"],
                    ["강서구", "2004.3.1.부터", "0.010", "0.0003"],
                    ["천가초(2015.2.28. 이전 전입)", "2015.3.1.부터", "0.017", "0.0005"],
                    ["천가초(2015.3.1. 이후 전입)", "2015.3.1. ~ 2016.2.29.", "0.010", "0.0003"],
                    ["천가초(2015.3.1. 이후 전입)", "2016.3.1.부터", "0.017", "0.0005"],
                    ["녹산·월내·월평·장안·좌천(해)·칠암", "2019.3.1. 이후 전입", "0.012", "0.0004"],
                    ["교육력 제고 지정학교", "2007.3.1.부터", "0.010", "0.0003"],
                ]),
            ],
        },
        "manual_checks": [
            "학교마다 지정된 날이 다르며 교육력 제고 학교는 정해진 날 이후 전입한 사람부터 인정합니다. 요령 26쪽과 가산점 평정 규정 13~15쪽에서 근무한 학교를 확인하세요.",
            THREE_YEAR_CHECK,
            "지정학교 사이를 연속하여 옮긴 경우에도 합하여 3년까지만 인정합니다. 2019.3.1.~2022.2.28. 농어촌학교 사이의 전보와 2024.2.29.까지 교육력 제고 학교 사이의 전보는 예외이므로 평정 규정 14~15쪽을 확인하세요.",
            "2012.3.1.부터 7~11번, 17번 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            LOCATION_OVERLAP_CHECK,
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_head",
        "category": "regional_bonus",
        "name": "3. 보직교사·파견교사·특수교육 순회교사 근무경력",
        "max_score": Decimal("1.75"),
        "scope": "regional",
        "formula": "월 0.021점 + 일 0.0007점(최대 1.75점). 순회교사는 최대 0.75점",
        "description": "1급 정교사나 전문상담교사 자격을 받은 뒤의 보직교사 경력, 부산교육청 소속기관 파견 경력, 특수교육 순회교사 경력을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[
                    ("head", "보직교사"),
                    ("dispatch", "부산교육청 소속기관 파견교사"),
                    ("itinerant", "특수교육지원센터 업무 겸임 순회교사"),
                ],
            ),
        },
        "rate_guide": {
            "title": "보직교사·파견교사·순회교사 평정표",
            "subtitle": "인정 기간 안의 경력만 계산합니다.",
            "tables": [
                table(["구분", "인정 시작일", "월", "일"], [
                    ["보직교사", "자격 취득 후", "0.021", "0.0007"],
                    ["소속기관 파견교사", "2002.1.1.", "0.021", "0.0007"],
                    ["특수교육 순회교사", "2016.3.1.", "0.021", "0.0007"],
                ]),
            ],
            "footnotes": ["1997.12.31.까지의 경력은 최대 1.25점"],
        },
        "notes": [
            "16번 특수교육 순회교사 가산점은 3번에 포함하여 계산합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1급 정교사 또는 전문상담교사 자격을 받은 뒤의 경력만 입력하세요. 보건교사 1급의 보직교사 경력은 2014.1.1.부터 인정합니다.",
            "한센병 환자 자녀 학급이나 통합학급 담당, 2001.12.31.까지의 특수학급 담당과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_specialist",
        "category": "regional_bonus",
        "name": "4. 장학사·교육연구사 근무경력",
        "max_score": Decimal("0.75"),
        "scope": "regional",
        "formula": "월 0.021점 + 일 0.0007점(최대 0.75점)",
        "description": "장학사 또는 교육연구사로 근무한 기간을 기록합니다.",
        "fields": period_fields("기관명"),
        "notes": [
            "2027.3.1.부터는 월 0.028점, 최대 1점으로 바뀌지만 2027.2.28. 평정에는 적용하지 않습니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_special_education",
        "category": "regional_bonus",
        "name": "5. 특수교육·한센병 관련 근무경력",
        "max_score": Decimal("1.25"),
        "scope": "regional",
        "formula": "구분별 월·일 점수 합계(최대 1.25점)",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "특수학교, 특수학급, 통합학급, 한센병 환자 자녀 학교(학급)에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[
                    ("special_school", "특수학교"),
                    ("special_class_before_1995", "특수학급 · 1994.9.22. 당시 담당자"),
                    ("special_class", "특수학급 · 그 뒤의 담당 경력"),
                    ("integrated_class", "통합학급"),
                    ("hansen_school", "한센병 환자 자녀 학교(학급)"),
                ],
            ),
        },
        "rate_guide": {
            "title": "특수교육·한센병 관련 평정표",
            "subtitle": "폐지된 가산점이므로 아래 기간의 경력만 인정합니다.",
            "tables": [
                table(["구분", "근무기간", "월", "일"], [
                    ["특수학교", "2005.2.28.까지", "0.0210", "0.0007"],
                    ["특수학급(1994.9.22. 당시 담당자)", "1985.3.1. ~ 1995.2.28.", "0.0210", "0.0007"],
                    ["특수학급", "1994.9.22. ~ 2005.2.28.", "0.0105", "0.0003"],
                    ["통합학급", "2002.1.1. ~ 2004.2.29.", "0.0053", "0.0001"],
                    ["한센병 환자 자녀 학교(학급)", "2006.2.28.까지", "0.0210", "0.0007"],
                ]),
            ],
        },
        "manual_checks": [
            "1994.9.22. 당시 특수학급 담당자는 1995.3.1. 이후 기간을 나누어 그 뒤의 담당 경력으로 입력하세요.",
            LOCATION_OVERLAP_CHECK,
            "한센병 환자 자녀 학급이나 통합학급은 보직교사 경력과 겹치면 유리한 하나만 입력하세요. 특수학급은 2002.1.1.부터 함께 인정합니다.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_certificate",
        "category": "regional_bonus",
        "name": "6. 자격증",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "가장 유리한 자격 하나 0.5점 또는 0.25점",
        "description": "정보화 관련 자격증, 영어교육 관련 자격증, 교원정보활용능력 인증서를 기록합니다.",
        "selection_guide": "자격이 여러 개이면 점수가 가장 높은 하나만 반영합니다.",
        "fields": {
            "label": field("자격증명", required=True),
            "event_date": field("취득일", input_type="date"),
            "variant": field(
                "자격 점수",
                required=True,
                input_type="select",
                help_text="아래 표에서 자격증에 맞는 점수를 확인하세요.",
                choices=[
                    ("high", "0.5점 자격"),
                    ("low", "0.25점 자격"),
                ],
            ),
        },
        "rate_guide": {
            "title": "자격증별 점수",
            "subtitle": "담당 과목과 관계없이 인정합니다.",
            "tables": [
                table(["자격", "0.50점", "0.25점"], [
                    ["정보화 국가기술자격", "기사·산업기사, 워드프로세서·컴퓨터활용능력 1급, 2012.1.1. 이후 워드프로세서", "기능사, 워드프로세서·컴퓨터활용능력 2·3급"],
                    ["영어교육(TESOL, CELTA, TEFL, TESL)", "180시간 이상 자격증, 석사·박사 학위", "120시간 이상 자격증"],
                    ["정보화 국가공인 민간자격", "최상위 급", "2·3위 급"],
                    ["부산교육청 교원정보활용능력 인증", "2004.3.1. 이후 취득", "-"],
                ]),
            ],
        },
        "manual_checks": [
            "민간자격증은 종목마다 인정하는 급이 다르므로 요령 29쪽의 표를 확인하세요. 공인 기간이 끝난 뒤에 취득한 자격증은 인정하지 않습니다.",
            "영어교육 자격증은 정규 대학이나 교육청 과정만 인정합니다. 사설학원 연계 단기과정과 원격과정은 제외하며, 연구실적으로 평정한 학위나 자격증도 입력하지 마세요.",
        ],
    },
    {
        "code": "busan_designated_school",
        "category": "regional_bonus",
        "name": "7~9·11·17·20. 교육감 연구학교와 유공 경력",
        "max_score": RESEARCH_SCHOOL_COMBINED_CAP,
        "scope": "regional",
        "formula": "구분별 월·일 점수를 구분별 상한까지 계산. 공통가산점 연구학교, 10번과 모두 합하여 최대 1.5점",
        "score_note": RESEARCH_SCORE_NOTE,
        "description": "교육감 지정 연구학교, 발명교실, 영재교육, 한국어학급, 안전체험학교 등에서 인정받은 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "경력 구분",
                required=True,
                input_type="select",
                help_text="아래 표에서 인정 기간과 상한을 확인하세요.",
                choices=[
                    ("research", "7. 교육감 지정 연구학교"),
                    ("invention", "8. 발명공작교실·교재생물 연구 중심학교"),
                    ("gifted", "9. 영재교육 담당"),
                    ("training_partner", "9. 연수 협력학교 업무 담당"),
                    ("english_center", "9. 거점 영어체험센터 업무 담당"),
                    ("new_school", "9. 개교학교 추진"),
                    ("youth", "11. 청소년단체 활동 지도"),
                    ("korean_class", "17. 귀국학생 특별학급·한국어학급"),
                    ("safety_school", "17. 안전체험학교"),
                    ("alternative_school", "20. 공립 대안학교"),
                ],
            ),
        },
        "rate_guide": {
            "title": "교육감 연구학교와 유공 경력 평정표",
            "subtitle": "유공교원으로 인정받은 기간만 계산합니다.",
            "tables": [
                table(["구분", "근무기간", "상한", "월", "일"], [
                    ["7. 교육감 지정 연구학교", "인정받은 기간", "1.50", "0.0100", "0.0003"],
                    ["8. 발명공작교실·교재생물", "2002.1.1. ~ 2008.12.31.", "0.75", "0.0105", "0.0003"],
                    ["8. 발명공작교실·교재생물", "2009.1.1.부터", "0.75", "0.0100", "0.0003"],
                    ["9. 영재교육", "인정받은 기간", "0.50", "0.0100", "0.0003"],
                    ["9. 연수 협력학교", "인정받은 기간", "0.50", "0.0100", "0.0003"],
                    ["9. 거점 영어체험센터", "인정받은 기간", "0.50", "0.0100", "0.0003"],
                    ["9. 개교학교 추진", "2023.3.1.부터 12개월", "0.50", "0.0100", "0.0003"],
                    ["11. 청소년단체 활동 지도", "2024.2.29.까지", "0.50", "0.0040", "0.0001"],
                    ["17. 귀국학생·한국어학급", "2016.3.1.부터", "0.50", "0.0100", "0.0003"],
                    ["17. 안전체험학교", "2024.3.1.부터", "0.50", "0.0100", "0.0003"],
                    ["20. 공립 대안학교", "2025.3.1.부터", "0.50", "0.0100", "0.0003"],
                ]),
            ],
            "footnotes": ["같은 번호의 경력은 합하여 상한을 적용", "2009.2.28.까지의 경력은 공통가산점 연구학교와 모두 합하여 최대 1.25점"],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "개교학교 추진은 개교일부터 12개월까지만 입력하세요.",
            RESEARCH_OVERLAP_CHECK,
            "2009.2.28.까지의 발명공작교실과 교재생물 경력은 연구학교 경력과 겹쳐도 함께 입력할 수 있습니다.",
            "도서·벽지, 농어촌·교육력 제고 학교 경력과는 2012.3.1.부터, 교육활동 우수교사 경력과는 항상 겹치는 기간에 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_teaching_practice",
        "category": "regional_bonus",
        "name": "10. 교육실습 협력학교 지도",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "실습지도 1주당 0.02점(학년도별 최대 0.12점). 최대 0.5점(2024.2.29.까지의 경력은 0.25점까지)",
        "score_note": RESEARCH_SCORE_NOTE,
        "description": "교육실습 협력학교에서 교육실습생을 지도한 학년도와 주수를 기록합니다.",
        "fields": {
            "institution": field("학교명", required=True),
            "year": field("학년도", required=True, input_type="number", min=2004, max=ASSESSMENT_SCHOOL_YEAR, step=1),
            "value": field("실습지도 주수", required=True, input_type="number", min=1, max=52, step=1),
        },
        "notes": [
            "한 학년도에 6주를 넘게 지도해도 0.12점까지 인정합니다.",
        ],
        "manual_checks": [
            "유공교원으로 인정받은 실적만 입력하세요.",
            RESEARCH_OVERLAP_CHECK,
            "2012.3.1.부터 도서·벽지, 농어촌·교육력 제고 학교 경력과 겹치면 유리한 하나만 입력하세요.",
        ],
    },
    {
        "code": "busan_excellent_teacher",
        "category": "regional_bonus",
        "name": "15. 교육활동 우수교사",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "시기별 월·일 점수 합계(최대 0.5점)",
        "score_note": LOCATION_SCORE_NOTE,
        "description": "학교장이 인정한 교육활동 우수교사로 근무한 기간을 기록합니다.",
        "fields": period_fields(),
        "rate_guide": {
            "title": "교육활동 우수교사 평정표",
            "subtitle": "근무 시기에 맞는 배점을 자동으로 적용합니다.",
            "tables": [
                table(["근무기간", "월", "일"], [
                    ["2013.9.1. ~ 2016.2.29.", "0.005", "0.00016"],
                    ["2016.3.1.부터", "0.007", "0.00020"],
                ]),
            ],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "도서·벽지, 농어촌·교육력 제고 학교, 연구학교와 7~11번, 17번 경력과 겹치는 기간은 유리한 하나만 입력하세요.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_roster_teacher",
        "category": "regional_bonus",
        "name": "18. 교감 승진후보자명부 등재 후 교사 근무경력",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "최초 1년 월 0.014점, 1년 초과 2년까지 월 0.028점(최대 0.5점)",
        "description": "교감 승진후보자명부에 처음 오른 해의 9월 1일부터 교사로 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 연차",
                required=True,
                input_type="select",
                help_text="2년 이상 근무했다면 기간을 나누어 입력하세요.",
                choices=[
                    ("first_year", "최초 1년"),
                    ("second_year", "1년 초과 2년까지"),
                ],
            ),
        },
        "rate_guide": {
            "title": "명부 등재 후 근무경력 평정표",
            "subtitle": "2018.3.1. 이후의 경력만 인정합니다.",
            "tables": [
                table(["근무 연차", "월", "일"], [
                    ["최초 1년", "0.014", "0.0004"],
                    ["1년 초과 2년까지", "0.028", "0.0009"],
                ]),
            ],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "연차마다 12개월까지만 입력하세요. 2017.3.31. 이전에 명부에 오른 사람은 2018.3.1.부터 계산합니다.",
            ABSENCE_CHECK,
        ],
    },
    {
        "code": "busan_balanced_school",
        "category": "regional_bonus",
        "name": "19. 교육균형발전 지정학교 근무경력",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "지역별 월·일 점수 합계(최대 0.5점)",
        "description": "교육균형발전을 위해 지정한 학교에서 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "지역",
                required=True,
                input_type="select",
                choices=[
                    ("west_north", "서부·북부"),
                    ("south", "남부"),
                ],
            ),
        },
        "rate_guide": {
            "title": "교육균형발전 지정학교 평정표",
            "subtitle": "2024.3.1. 이후의 경력만 인정합니다.",
            "tables": [
                table(["지역", "월", "일"], [
                    ["서부·북부", "0.0033", "0.00011"],
                    ["남부", "0.0017", "0.00005"],
                ]),
            ],
        },
        "notes": [
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "가산점 평정 규정의 별표 6에서 지정학교인지 확인하세요.",
            ABSENCE_CHECK,
        ],
    },
]

ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
CATEGORY_BY_CODE = {category["code"]: category for category in CATEGORIES}
for item in ITEMS:
    item.update(rule_region="busan", rule_year=CURRENT_RULE_YEAR, manual_label=MANUAL_LABEL)
    if "rate_guide" in item:
        item["rate_guide"]["after"] = "variant" if "variant" in item["fields"] else "end_date"
for category in CATEGORIES:
    category["items"] = [item for item in ITEMS if item["category"] == category["code"]]
