"""Daejeon 2027 input definitions, rate tables and category/item limits.

Besides the input fields, an item may hold data for calc/new/region_score_item.html:
``selection_guide`` (which records are counted), ``score_note`` (how the item score
is adjusted), ``rate_guide`` (tables shown under the 구분 field) and
``manual_checks`` (rules shown on screen but not calculated automatically).
"""
from decimal import Decimal
from .policy import (
    ASSESSMENT_DATE, ASSESSMENT_SCHOOL_YEAR, CURRENT_RULE_YEAR, JOB_TRAINING_START, MANUAL_LABEL,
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
        "name": "대전 선택가산점",
        "short_name": "선택가산점",
        "max_score": Decimal("9.616"),
        "description": "대전 초등교사에게 적용되는 선택가산점을 기록합니다.",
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
OVERLAP_CHECK = "같은 기간의 경력이 아래와 겹치면 유리한 하나만 인정하므로 하나만 입력하세요. 겹친 기간은 자동으로 제외하지 않습니다."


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
            "휴직·직위해제·정직 기간은 원칙적으로 제외합니다. 육아휴직처럼 전부 인정되는 휴직과 유학·연수휴직처럼 절반만 인정되는 휴직이 있으니 확인하세요.",
        ],
    },
    {
        "code": "work_performance",
        "category": "work",
        "name": "근무성적평정",
        "max_score": Decimal("100"),
        "scope": "national",
        "formula": "최근 5개 학년도 중 유리한 3개 학년도를 선택한 뒤, 최근순으로 34% + 33% + 33% 반영",
        "description": "최근 5개 학년도(2022~2026학년도)의 근무성적평정점과 다면평가점의 합산점을 입력합니다. 그중 유리한 3개 학년도를 자동으로 선택합니다.",
        "selection_guide": "최근 5개 학년도 중 합산 결과가 가장 높은 3개가 선택됩니다. 초록색 ‘점수 반영’ 표시가 실제 계산에 사용된 학년도입니다.",
        "fields": {
            "year": field(
                "평정 학년도", required=True, input_type="number",
                min=ASSESSMENT_SCHOOL_YEAR - 4, max=ASSESSMENT_SCHOOL_YEAR, step=1,
            ),
            "value": field("합산점", required=True, input_type="number", min=0, max=100, step="0.001"),
        },
        "notes": [
            "근무성적평정점과 다면평가 합산점은 사용자가 확인한 값을 직접 입력합니다.",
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
            "이전 대전 화면에 입력한 교감 자격연수 성적은 기준이 달라 이어서 계산하지 않습니다. 1급 정교사 자격연수 성적을 새로 입력해주세요.",
        ],
        "manual_checks": [
            "전문상담교사, 1급 보건교사, 1급 정교사 자격 취득 후의 사서교사 자격연수 성적도 사용할 수 있습니다. 하나만 입력하세요.",
            "하나의 자격연수를 나누어 이수하여 성적이 둘 이상이면 평균을 계산해 입력하세요.",
            "평어로 받은 성적은 최상위 등급 90점, 그다음 등급 85점, 셋째 등급 이하 80점으로 입력하세요.",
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
                help_text="환산성적: 95점 초과 100점, 90점 초과 95점, 85점 초과 90점, 85점 이하 85점",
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
            "해당 직위에서 최근 10년 이내에 수료한 60시간 이상의 직무연수만 인정됩니다. 10년 2개월까지 인정하던 특례는 2025학년도 평정으로 끝났습니다.",
            "만점의 60% 미만인 성적은 평정하지 않습니다.",
            "120시간이나 180시간 이상의 연수도 1회로 봅니다.",
            "한국사 자격요건에 사용한 연수라도 자동으로 가져오지 않으며 이 화면에서 별도로 입력합니다.",
        ],
        "manual_checks": [
            "같은 직무연수를 이 항목과 공통가산점의 연수 학점에 함께 쓸 수 없습니다. 유리한 한쪽에만 입력하세요.",
            "같은 기관의 같은 과정은 다음 해까지 다시 이수해도 인정하지 않습니다. 같거나 비슷한 과정은 하나만 입력하세요.",
        ],
    },
    {
        "code": "training_research",
        "category": "training",
        "name": "연구실적",
        "max_score": Decimal("3"),
        "scope": "national",
        "formula": "연구대회 학년도별 최고 1건 + 학위 1개, 합계 최대 3점",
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
            "실제 인정 여부와 공동연구 인원은 표창장 사본 또는 수상 확인원을 기준으로 확인하세요.",
        ],
        "manual_checks": [
            "2002.1.1.~2004.2.29.의 수업연구대회 입상실적은 여기가 아니라 선택가산점 8번에 입력하세요.",
            "자격연수 성적으로 이미 평정한 석사학위는 입력하지 마세요.",
            "석사학위 2개를 합산하려면 두 학위 모두 2005년 1학기까지 입학한 과정이어야 합니다.",
        ],
    },
    {
        "code": "common_research_school",
        "category": "common_bonus",
        "name": "연구학교 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "월 0.018점 + 일 0.0006점(최대 1점). 선택가산점 9번과 합하여 최대 1점",
        "description": "교육부장관 지정 연구·시범·실험학교와 교육대학교·교원대학교 부설초등학교 근무기간을 기록합니다.",
        "fields": period_fields("연구학교명"),
        "notes": ["1973.1.1. 이후 경력부터 인정합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요. 선택가산점 9번의 교육감 지정 연구학교와 겹치는 기간도 같습니다.",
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
            "2012.8.31.까지의 연수는 이전 학점화 기준을 적용하므로 인정받은 학점을 확인해 입력하세요.",
            "2013.12.31.까지 받은 연수는 기간이 겹치면 하나만 인정합니다.",
        ],
    },
    {
        "code": "common_school_violence",
        "category": "common_bonus",
        "name": "학교폭력 예방 및 대응 관련 실적",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "학년도별 0.1점(최대 1점)",
        "description": "학교폭력 예방 및 대응 실적을 학년도별로 기록합니다.",
        "fields": {
            "institution": field("학교명", required=True),
            "year": field("학년도", required=True, input_type="number", min=2013, max=ASSESSMENT_SCHOOL_YEAR, step=1),
        },
        "notes": ["한 학년도의 실적 전체를 하나로 보아 0.1점만 인정합니다. 선정된 학년도만 입력하세요."],
    },
    {
        "code": "daejeon_island_remote",
        "category": "regional_bonus",
        "name": "1. 도서·벽지 근무경력",
        "max_score": Decimal("2"),
        "scope": "regional",
        "formula": "급지별 월·일 점수 합계. 1998.1.1. 이후 취득분은 최대 0.612점, 전체 최대 2점",
        "description": "도서·벽지교육진흥법에 규정된 교육기관이나 교육행정기관의 근무기간과 급지를 기록합니다.",
        "fields": {
            **period_fields("학교·기관명"),
            "variant": field(
                "급지",
                required=True,
                input_type="select",
                choices=[("grade_ga", "가지역"), ("grade_na", "나지역"), ("grade_da", "다지역"), ("grade_ra", "라지역")],
            ),
        },
        "rate_guide": {
            "title": "도서·벽지 급지별 평정표",
            "subtitle": "급지에 따른 월·일 평정점입니다.",
            "tables": [table(["급지", "월", "일"], [
                ["가", "0.042", "0.00140"],
                ["나", "0.034", "0.00113"],
                ["다", "0.025", "0.00083"],
                ["라", "0.017", "0.00057"],
            ])],
            "footnotes": ["1997.12.31. 이전 취득분 2.0점까지", "1998.1.1. 이후 취득분 0.612점까지"],
        },
        "notes": [
            "급지는 근무 당시의 지정 내용을 확인하세요. 지정이 해제된 학교는 해제된 때까지의 기간만 입력합니다.",
            "1998.1.1.을 넘는 기간은 자동으로 나누어 각각의 상한을 적용합니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "2002.3.1. 이후 다른 시·도에서 대전으로 전입했다면 다른 시·도에서 얻은 도서·벽지 가산점은 0점입니다. 그 기간은 입력하지 마세요.",
            f"{OVERLAP_CHECK} 한센병환자 자녀 학교·학급, 특수학교·특수학급·통합학급, 장학사·교육연구사, 농촌학교 경력",
        ],
    },
    {
        "code": "daejeon_hansen",
        "category": "regional_bonus",
        "name": "2. 한센병환자 자녀 학교·학급 근무경력",
        "max_score": Decimal("1.25"),
        "scope": "regional",
        "formula": "월 0.021점 + 일 0.0007점(최대 1.25점)",
        "description": "학생 전체가 한센병환자 자녀인 학교(분교 포함)에 근무하거나 한센병환자 자녀가 있는 학급을 담당한 기간을 기록합니다.",
        "fields": period_fields(),
        "notes": ["2027.3.1.부터 폐지되는 가산점이며 이번 평정까지 인정합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "2007.3.1. 이후 다른 시·도에서 대전으로 전입했다면 이 가산점은 0점입니다. 입력하지 마세요.",
            f"{OVERLAP_CHECK} 도서·벽지, 특수학급·통합학급, 농촌학교, 보직교사(한센병환자 자녀 학급 담당과 겹칠 때) 경력",
        ],
    },
    {
        "code": "daejeon_special_education",
        "category": "regional_bonus",
        "name": "3. 특수학교·특수학급 근무경력",
        "max_score": Decimal("1.25"),
        "scope": "regional",
        "formula": "특수학교 월 0.021점, 특수학급 월 0.0105점. 1998.1.1. 이후 취득분은 최대 0.625점, 전체 최대 1.25점",
        "description": "일반교사로서 특수학교에 근무하거나 특수학급을 직접 담당한 기간을 기록합니다. 2004.2.29.까지의 경력만 인정합니다.",
        "fields": {
            **period_fields(),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[("special_school", "특수학교 근무"), ("special_class", "특수학급 직접 담당")],
            ),
        },
        "rate_guide": {
            "title": "특수학교·특수학급 평정표",
            "subtitle": "2004.2.29.까지의 경력만 인정합니다.",
            "tables": [table(["구분", "적용 기간", "월", "일"], [
                ["특수학교", "2004.2.29.까지", "0.021", "0.00070"],
                ["특수학급 (1994.9.22. 이전부터 담당)", "1995.2.28.까지", "0.021", "0.00070"],
                ["특수학급 (1994.9.22. 이전부터 담당)", "1995.3.1. ~ 2004.2.29.", "0.0105", "0.00035"],
                ["특수학급 (1994.9.22. 이후 담당)", "2004.2.29.까지", "0.0105", "0.00035"],
            ])],
            "footnotes": ["1997.12.31. 이전 취득분 1.25점까지", "1998.1.1. 이후 취득분 0.625점까지"],
        },
        "notes": [
            "1994.9.22. 전부터 이어서 담당한 특수학급은 처음 담당한 날을 시작일로 하여 한 기록으로 입력하세요. 시작일로 배점을 구분합니다.",
            "2004.3.1. 이후 기간은 점수에 반영하지 않습니다.",
        ],
        "manual_checks": [
            f"{OVERLAP_CHECK} 도서·벽지, 한센병환자 자녀 학교·학급, 농촌학교 경력",
        ],
    },
    {
        "code": "daejeon_leadership",
        "category": "regional_bonus",
        "name": "4. 보직교사·늘봄지원실장 근무경력",
        "max_score": Decimal("1.75"),
        "scope": "regional",
        "formula": "월 0.021점 + 일 0.0007점. 두 경력을 합하여 최대 1.75점",
        "description": "1급 정교사로서 보직교사로 근무한 기간과 늘봄지원실장(임기제 교육연구사)으로 근무한 기간을 기록합니다.",
        "fields": {
            **period_fields("학교·기관명"),
            "variant": field(
                "경력 구분",
                required=True,
                input_type="select",
                choices=[("head_teacher", "보직교사"), ("neulbom_head", "늘봄지원실장(임기제 교육연구사)")],
            ),
        },
        "rate_guide": {
            "title": "보직교사·늘봄지원실장 평정표",
            "subtitle": "두 경력의 배점은 같습니다.",
            "tables": [table(["구분", "인정 기간", "월", "일"], [
                ["보직교사", "1971.1.25.부터", "0.021", "0.00070"],
                ["늘봄지원실장", "2025.3.1.부터", "0.021", "0.00070"],
            ])],
            "footnotes": ["1997.12.31. 이전 보직교사 경력은 5년(1.26점)까지", "합산 상한 1.75점"],
        },
        "notes": [
            "1997.12.31.까지의 보직교사 경력은 5년까지만 인정하고, 그 이상은 1998.1.1. 이후 경력으로만 채울 수 있습니다.",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "1급 정교사 자격을 취득한 뒤의 보직교사 경력만 입력하세요. 보직교사 직무대리 경력은 인정하지 않습니다.",
            f"{OVERLAP_CHECK} 한센병환자 자녀 학급, 통합학급 담당 경력",
        ],
    },
    {
        "code": "daejeon_education_specialist",
        "category": "regional_bonus",
        "name": "5. 장학사·교육연구사 근무경력",
        "max_score": Decimal("0.756"),
        "scope": "regional",
        "formula": "2025.2.28.까지 월 0.021점, 2025.3.1.부터 월 0.0075점(최대 0.756점)",
        "description": "장학사·교육연구사로 근무한 기간을 기록합니다. 2025.3.1. 전후의 배점은 자동으로 나누어 계산합니다.",
        "fields": period_fields("기관명"),
        "rate_guide": {
            "title": "장학사·교육연구사 평정표",
            "subtitle": "근무기간에 따라 배점이 다릅니다.",
            "tables": [table(["근무기간", "월", "일"], [
                ["2025.2.28.까지", "0.021", "0.00070"],
                ["2025.3.1.부터", "0.0075", "0.00025"],
            ])],
            "footnotes": ["상한 0.756점"],
        },
        "notes": [AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "임기제 교육전문직원 경력은 인정하지 않습니다. 늘봄지원실장 경력은 4번에 입력하세요.",
            "도서·벽지 근무경력과 기간이 겹치면 유리한 하나만 입력하세요.",
        ],
    },
    {
        "code": "daejeon_it_certificate",
        "category": "regional_bonus",
        "name": "6. 정보화 관련 국가기술자격증",
        "max_score": Decimal("0.75"),
        "scope": "regional",
        "formula": "자격증별 0.75점 또는 0.5점(최대 0.75점)",
        "description": "국가기술자격법에 따른 정보화 관련 자격증을 기록합니다. 표에 있는 자격증만 인정합니다.",
        "fields": {
            "label": field("자격증명", required=True),
            "event_date": field("취득일", required=True, input_type="date"),
            "variant": field(
                "자격 구분",
                required=True,
                input_type="select",
                choices=[
                    ("level_1", "정보처리기사·산업기사, 워드프로세서 1급, 컴퓨터활용능력 1급 등 · 0.75점"),
                    ("level_2", "정보처리기능사, 워드프로세서 2·3급, 컴퓨터활용능력 2·3급 등 · 0.5점"),
                ],
            ),
        },
        "rate_guide": {
            "title": "정보화 자격증 평정표",
            "subtitle": "아래 자격증만 인정합니다.",
            "tables": [table(["평정점", "자격증"], [
                ["0.75", "정보처리기사, 정보처리산업기사, 워드프로세서 1급, 워드프로세서(급수 없음), 컴퓨터활용능력 1급"],
                ["0.5", "정보기기운용기능사, 정보처리기능사, 워드프로세서 2·3급, 컴퓨터활용능력 2·3급"],
            ])],
            "footnotes": ["합계 상한 0.75점"],
        },
        "notes": ["급수가 없는 워드프로세서 자격증은 1급과 같은 점수로 인정합니다."],
        "manual_checks": ["같은 종목의 여러 급수를 함께 인정하는지는 편람에 나와 있지 않습니다. 가장 높은 급수 하나만 입력하세요."],
    },
    {
        "code": "daejeon_rural",
        "category": "regional_bonus",
        "name": "7. 농촌학교 근무경력",
        "max_score": Decimal("0.36"),
        "scope": "regional",
        "formula": "월 0.01점 + 일 0.00033점(최대 0.36점)",
        "description": "농촌교육 진흥을 위해 대전광역시교육감이 지정한 학교의 근무기간을 기록합니다. 2002.1.1.부터 인정합니다.",
        "fields": period_fields(),
        "notes": [
            "해당 학교: 기성초(길헌분교 포함), 동명초, 장동초, 세천초, 산서초, 산흥초",
            AFTER_ASSESSMENT_NOTE,
        ],
        "manual_checks": [
            "2006.2.28. 이전에 다른 시·도에서 전입했다면 다른 시·도의 농어촌학교 경력은 2002.1.1.~2006.2.28. 기간만 인정합니다.",
            "2006.3.1. 이후에 전입했다면 다른 시·도의 농어촌학교 경력은 인정하지 않습니다.",
            f"{OVERLAP_CHECK} 도서·벽지, 한센병환자 자녀 학교·학급, 특수학교·특수학급·통합학급 경력",
        ],
    },
    {
        "code": "daejeon_lesson_contest",
        "category": "regional_bonus",
        "name": "8. 수업연구대회 입상실적",
        "max_score": Decimal("0.5"),
        "scope": "regional",
        "formula": "1등급 0.1점, 2등급 0.075점, 3등급 0.05점(최대 0.5점)",
        "description": "2002.1.1.부터 2004.2.29.까지의 수업연구대회 입상실적을 기록합니다.",
        "fields": {
            "label": field("대회명", required=True),
            "event_date": field("입상일", required=True, input_type="date", min="2002-01-01", max="2004-02-29"),
            "variant": field(
                "입상 등급",
                required=True,
                input_type="select",
                choices=[("grade_1", "1등급 · 0.1점"), ("grade_2", "2등급 · 0.075점"), ("grade_3", "3등급 · 0.05점")],
            ),
        },
        "notes": ["2002.1.1. 이전과 2004.3.1. 이후의 수업연구대회 실적은 연수성적의 연구실적에 입력합니다."],
    },
    {
        "code": "daejeon_designated_research",
        "category": "regional_bonus",
        "name": "9. 교육감 지정 연구학교 등 근무경력",
        "max_score": Decimal("1"),
        "scope": "regional",
        "formula": "구분별 월·일 점수 합계. 공통가산점 연구학교와 합하여 최대 1점",
        "score_note": "현재 점수는 공통가산점의 연구학교 근무경력과 합산한 1.0점 상한을 적용한 값입니다. 각 기록점수는 합산 상한 적용 전의 값입니다.",
        "description": "교육감 지정 연구학교, 공주교대 대용부설 대전지역 초등학교, 직속기관 파견 등의 근무기간을 기록합니다.",
        "fields": {
            **period_fields("학교·기관명"),
            "variant": field(
                "근무 구분",
                required=True,
                input_type="select",
                choices=[
                    ("superintendent", "교육감 지정 연구·시범·실험학교"),
                    ("attached_school", "공주교대 대용부설 대전지역 초등학교"),
                    ("marine_center", "해양수련원 파견"),
                    ("institute", "교육연수원·교육과학연구원·교육정보원 파견"),
                    ("early_childhood", "유아교육진흥원 파견"),
                    ("career_center", "진로융합교육원 파견"),
                    ("special_center", "특수교육원·특수교육지원센터 순회교육"),
                ],
            ),
        },
        "rate_guide": {
            "title": "교육감 지정 연구학교 등 평정표",
            "subtitle": "구분과 근무기간에 따른 월·일 평정점입니다.",
            "tables": [table(["구분", "인정 기간", "월", "일"], [
                ["교육감 지정 연구학교", "1973.1.1.부터", "0.010", "0.00033"],
                ["공주교대 대용부설 초등학교", "2005.2.28.까지", "0.018", "0.00060"],
                ["공주교대 대용부설 초등학교", "2005.3.1.부터", "0.010", "0.00033"],
                ["해양수련원 파견", "2006.3.1.부터", "0.018", "0.00060"],
                ["교육연수원·교육과학연구원·교육정보원 파견", "2009.3.1.부터", "0.010", "0.0003"],
                ["유아교육진흥원 파견", "2014.3.1.부터", "0.010", "0.0003"],
                ["진로융합교육원 파견", "2026.3.1.부터", "0.010", "0.0003"],
                ["특수교육원·특수교육지원센터 순회교육", "2015.3.1.부터 (5년까지)", "0.010", "0.0003"],
            ])],
            "footnotes": ["공통가산점 연구학교와 합산 상한 1.0점"],
        },
        "notes": ["특수교육원·특수교육지원센터 순회교육 경력은 5년(0.6점)까지만 반영합니다.", AFTER_ASSESSMENT_NOTE],
        "manual_checks": [
            "연구학교 경력이 서로 겹치면 유리한 하나만 입력하세요. 공통가산점의 교육부 지정 연구학교와 겹치는 기간도 같습니다.",
        ],
    },
]

ITEM_BY_CODE = {item["code"]: item for item in ITEMS}
CATEGORY_BY_CODE = {category["code"]: category for category in CATEGORIES}
for item in ITEMS:
    item.update(rule_region="daejeon", rule_year=CURRENT_RULE_YEAR, manual_label=MANUAL_LABEL)
    if "rate_guide" in item:
        item["rate_guide"]["after"] = "variant" if "variant" in item["fields"] else "end_date"
for category in CATEGORIES:
    category["items"] = [item for item in ITEMS if item["category"] == category["code"]]
