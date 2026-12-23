"""교차검증용 설계 예시. 애플리케이션에서 import하지 않으며 규정 확정본이 아니다.

실행: python docs/reviews/claude-crosscheck-2026-10-20/reference_examples.py
표준 라이브러리만 사용한다. DB, 파일 저장, 네트워크 및 실제 계산 모듈 호출 없음.
자체 테스트는 예시의 일관성을 검사하며 교육청 규정 검증을 대신하지 않는다.
"""
from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
import unittest

D = Decimal
ZERO = D("0")


class NeedsReview(ValueError):
    """필요한 증빙·정책이 없으면 점수를 추측하지 않는다."""


def qualification_example(state, raw=None):
    """전남 교감 자격연수 대상자 선발 예시(계수 .025). None은 미입력 결과.

    completed_without_score는 연수 이수와 무성적 상태를 확인한 경우만 허용한다.
    실제 성적이 0점인 경우와 공란은 다르다. 분할 연수 평균은 별도 검토 대상.
    """
    if state == "unentered":
        return None
    if state == "completed_without_score":
        if raw is not None:
            raise NeedsReview("무성적 상태와 숫자 성적을 동시에 사용하지 마세요.")
        raw = D("80")
    elif state == "scored":
        if raw is None or not ZERO <= raw <= D("100"):
            raise NeedsReview("실제 성적과 이수 여부를 확인하세요.")
        if raw < D("60"):
            return ZERO
        raw = max(raw, D("80"))
    else:
        raise NeedsReview("확인 불능·평어·학점·분할 연수는 별도 환산 정책이 필요합니다.")
    return (D("9") - (D("100") - raw) * D(".025")).quantize(D(".0001"), rounding=ROUND_HALF_UP)


def recursive_missing_example(latest, previous_anchor, missing_count):
    """원문 인쇄 26쪽의 예시만 재현. 교사 5년 선택의 완성 알고리즘이 아니다.

    원문은 교사에서 승진한 교감의 예시다. 교사 선발로 일반화 가능한지 질의할 것.
    """
    values = []
    current = latest
    for _ in range(missing_count):
        current = (current + previous_anchor) / 2
        values.append(current)
    return values


def select_confirmed_work_years(states):
    """미입력과 공식 미평정을 구분하고, 확인된 점수만으로 최대 가중합을 선택한다.

    states: {year: (state, score)}. 공식 미평정은 보정 정책 검토 전 자동 채움 금지.
    실제 적용에는 5개 학년도 범위 및 과거 평정점 조회도 필요하다.
    """
    if len(states) != 5 or any(state != "scored" or score is None for state, score in states.values()):
        raise NeedsReview("5개 학년도의 입력 상태·공식 미평정 여부와 보정 기준을 확인하세요.")
    candidates = sorted(((year, score) for year, (_, score) in states.items()), reverse=True)
    weights = (D(".34"), D(".33"), D(".33"))
    chosen = max(combinations(candidates, 3), key=lambda rows: sum(
        (score * weight for (_, score), weight in zip(rows, weights)), ZERO))
    raw = sum((score * weight for (_, score), weight in zip(chosen, weights)), ZERO)
    return chosen, raw.quantize(D(".001"), rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class JobCourse:
    identity: str
    raw_score: Decimal
    completed: date
    hours: int
    recognition_confirmed: bool


def job_training_example(courses):
    """성적용 1개 + 그 밖의 이수용 최대 2개. 과정 동일성은 확인된 ID로 입력.

    동일·유사 과정 인정은 이 예시에서 추론하지 않는다. 실제 모델에 과정 식별·증빙이 필요하다.
    """
    by_identity = {}
    for course in courses:
        if not course.recognition_confirmed or not course.identity:
            raise NeedsReview("인정기관·직위·동일/유사 과정 여부를 먼저 확인하세요.")
        if not ZERO <= course.raw_score <= D("100"):
            raise NeedsReview("연수성적은 0~100점이어야 합니다.")
        if not date(2016, 1, 1) <= course.completed <= date(2026, 2, 28) or course.hours < 60 or course.raw_score < 60:
            continue
        old = by_identity.get(course.identity)
        if old is None or course.raw_score > old.raw_score:
            by_identity[course.identity] = course
    selected = sorted(by_identity.values(), key=lambda course: course.raw_score, reverse=True)[:3]
    if not selected:
        return ZERO
    raw = selected[0].raw_score
    converted = D("100") if raw > 95 else D("95") if raw > 90 else D("90") if raw > 85 else D("85")
    return converted * D("6") / 100 + D("6") * (len(selected) - 1)


def research_year_example(day):
    """연구대회용 원문 2016 특례 예시. 다른 가산점에 일괄 재사용하지 않는다."""
    if day is None:
        raise NeedsReview("입상일 없이 연간 한도 적용을 완료할 수 없습니다.")
    if date(2016, 1, 1) <= day <= date(2017, 2, 28):
        return 2016
    if day < date(2016, 1, 1):
        return day.year
    return day.year - (day.month < 3)


@dataclass(frozen=True)
class Award:
    occurred: date | None
    points: Decimal
    quantity: int = 1


def best_award_per_year_example(awards, year_rule):
    """연구대회·타목 등은 각 규정에 맞는 year_rule을 명시적으로 주입한다."""
    best = {}
    for award in awards:
        if award.occurred is None or award.quantity != 1:
            raise NeedsReview("실적일과 건별 기록이 필요합니다. 날짜 없는 묶음 횟수를 자동 합산하지 마세요.")
        year = year_rule(award.occurred)
        best[year] = max(best.get(year, ZERO), award.points)
    return sum(best.values(), ZERO)


def degree_example(points, historical_exception_confirmed=False):
    """특례 없는 인정 학위만 가정. 과거 복수 학위 특례는 별도 판단이 필요하다."""
    if historical_exception_confirmed:
        raise NeedsReview("2005년 1학기 입학 등 특례와 전공·중복 사용을 별도 검증하세요.")
    return max(points, default=ZERO)


def next_month(day):
    year = day.year + (day.month == 12)
    month = 1 if day.month == 12 else day.month + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def lesson_spacing_example(rows):
    """2022년 이후의 분명한 간격 사례만 예시. 정확히 한 달 경계는 판단 보류."""
    ordered = sorted(rows, key=lambda row: row.occurred)
    for left, right in zip(ordered, ordered[1:]):
        if right.occurred == next_month(left.occurred):
            raise NeedsReview("'1개월 이내' 경계일 포함 여부와 월말 처리에 대한 확인이 필요합니다.")
        if right.occurred < next_month(left.occurred):
            return False
    return True


def good_lesson_example(rows, confirmed_annual_limit):
    """한 학년도·2022년 이후의 인정 수업만 입력하는 제한된 설계 예시.

    한도 4는 소속/파견 근거와 기간을 검증한 경우만 전달한다. 교과·중복 수업도 별도 검증.
    """
    if confirmed_annual_limit not in (2, 4):
        raise NeedsReview("일반 2회/적격 소속·파견 4회와 해당 기간을 확인하세요.")
    if any(row.occurred is None or row.quantity != 1 for row in rows):
        raise NeedsReview("수업 공개일과 건별 실적을 확인하세요.")
    if len({day.occurred.year - (day.occurred.month < 3) for day in rows}) > 1:
        raise NeedsReview("이 예시는 한 학년도만 다룹니다.")
    if any(row.occurred < date(2022, 1, 1) for row in rows):
        raise NeedsReview("2021년까지의 월 1회 기준은 별도 정책으로 검토하세요.")
    scores = [ZERO]
    for count in range(1, min(confirmed_annual_limit, len(rows)) + 1):
        for selected in combinations(rows, count):
            if lesson_spacing_example(selected):
                scores.append(sum((row.points for row in selected), ZERO))
    return max(scores)


def require_period_classification(start, end, allowed_start, allowed_end):
    """유효기간을 넘으면 목/근무 형태를 확인하고 구간을 나누는 검토 예시."""
    if start is None or end is None or not allowed_start <= start <= end <= allowed_end:
        raise NeedsReview("기간 또는 목을 확인하고 인정기간 경계에서 나누세요.")
    return start, end


def leadership_allocation_example(base, supplement, qualification, eligibility_confirmed):
    """실제 코드 미적용. 원문 인정요건·기간 확인 후 보완/미사용분을 분리하는 예시."""
    if not eligibility_confirmed or qualification is None:
        raise NeedsReview("기본 1점 도달 이후의 적격 경력과 자격연수 점수를 먼저 확인하세요.")
    available = min(supplement, D(".25"))
    used = min(available, max(D("9") - qualification, ZERO))
    # unused를 제6호에 자동 가산하지 않는다. 동일 경력 재사용 및 잔여 경력 배분 확인 필요.
    return {"leadership": min(base, D("1")) + used, "unused": available - used}


def confirmed_legacy_classification(record_id, target, user_confirmed):
    """DB를 수정하지 않는 재분류 제안. 제목/학교명으로 목을 추측하지 않는다."""
    if not user_confirmed or target not in {"ga", "na", "da", "ra", "ah"}:
        raise NeedsReview("기존 regular의 실제 목과 증빙을 사용자에게 확인하세요.")
    return {"record_id": record_id, "proposed_variant": target}


class CrosscheckExamplesTests(unittest.TestCase):
    def test_empty_and_completed_without_score_are_different(self):
        self.assertIsNone(qualification_example("unentered"))
        self.assertEqual(qualification_example("completed_without_score"), D("8.5"))
        self.assertEqual(qualification_example("scored", D("55")), ZERO)
        self.assertEqual(qualification_example("scored", D("70")), D("8.5"))
        self.assertEqual(qualification_example("scored", D("90.1234")), D("8.7531"))

    def test_missing_example_is_not_flat_90(self):
        self.assertEqual(recursive_missing_example(D("95"), D("85"), 2), [D("90"), D("87.5")])
        with self.assertRaises(NeedsReview):
            select_confirmed_work_years({2025: ("scored", D("95")), 2024: ("unentered", None)})

    def test_weighted_selection(self):
        states = {year: ("scored", D(score)) for year, score in [(2025,"99"), (2024,"100"), (2023,"100"), (2022,"98.99"), (2021,"0")]}
        selected, score = select_confirmed_work_years(states)
        self.assertEqual([year for year, _ in selected], [2024, 2023, 2022])
        self.assertEqual(score, D("99.667"))

    def test_distinct_training_courses(self):
        courses = [JobCourse(str(index), D(score), date(2025, 5, 1), 60, True)
                   for index, score in enumerate(["95", "88", "87"])]
        self.assertEqual([job_training_example(courses[:count]) for count in [1, 2, 3]], [D("5.7"), D("11.7"), D("17.7")])
        self.assertEqual(job_training_example([courses[0], courses[0]]), D("5.7"))

    def test_year_boundary_and_undated_records(self):
        rows = [Award(date(2016, 1, 20), D("1.5")), Award(date(2016, 8, 20), D("1"))]
        self.assertEqual(best_award_per_year_example(rows, research_year_example), D("1.5"))
        with self.assertRaises(NeedsReview):
            best_award_per_year_example([Award(None, D("1.5"))], research_year_example)
        with self.assertRaises(NeedsReview):
            best_award_per_year_example([Award(date(2024, 5, 1), D(".25"), 2)], research_year_example)

    def test_one_degree_without_exception(self):
        self.assertEqual(degree_example([D("1.5"), D("1")]), D("1.5"))
        with self.assertRaises(NeedsReview):
            degree_example([D("1.5"), D("1")], historical_exception_confirmed=True)

    def test_lesson_spacing_and_explicit_annual_limit(self):
        close = [Award(date(2024, 4, day), D(".08")) for day in [1, 2, 3, 4]]
        spaced = [Award(date(2024, month, 1), D(".08")) for month in [3, 5, 7, 9]]
        self.assertEqual(good_lesson_example(close, 2), D(".08"))
        self.assertEqual(good_lesson_example(spaced, 2), D(".16"))
        self.assertEqual(good_lesson_example(spaced, 4), D(".32"))
        with self.assertRaises(NeedsReview):
            good_lesson_example([Award(date(2024, 4, 1), D(".08")), Award(date(2024, 5, 1), D(".08"))], 2)

    def test_period_legacy_and_leadership_require_confirmation(self):
        with self.assertRaises(NeedsReview):
            require_period_classification(date(2024, 1, 1), date(2024, 2, 29), date(2002, 3, 1), date(2012, 5, 31))
        with self.assertRaises(NeedsReview):
            confirmed_legacy_classification("example", "da", False)
        self.assertEqual(confirmed_legacy_classification("example", "da", True)["proposed_variant"], "da")
        self.assertEqual(leadership_allocation_example(D("1"), D(".25"), D("8.95"), True), {"leadership": D("1.05"), "unused": D(".20")})


if __name__ == "__main__":
    unittest.main()
