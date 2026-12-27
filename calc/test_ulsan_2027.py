"""Ulsan 2027 rules, checked against the 2027년도 교육공무원승진규정에 따른 사무처리요령."""
import ast
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .forms import ScoreRecordInputForm
from .models import Profile, RegionPortfolio, ScoreRecord
from .scoring.registry import get_ruleset
from .services import calculate_item_score_from_records, calculate_record_score, mark_selected_records, score_summary, score_summary_from_records


EXAMPLES = {
    "career_history": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2027-02-28", "variant": "base_ga"},
    "work_performance": {"year": "2026", "value": "90"},
    "training_qualification": {"label": "1급 정교사 자격연수", "value": "90"},
    "training_job": {"label": "예시연수", "event_date": "2026-06-01", "value": "92", "extra_value": "60"},
    "training_research": {"label": "석사학위", "event_date": "2025-06-01", "variant": "score_1_5"},
    "common_research_school": {"institution": "연구학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "common_foreign_institution": {"institution": "재외기관", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "common_training_credit": {"label": "학점연수", "year": "2026", "value": "6"},
    "common_school_violence": {"institution": "예시학교", "year": "2026"},
    "ulsan_island_remote": {"institution": "예시분교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "soho_new"},
    "ulsan_special_condition": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_na"},
    "ulsan_leadership": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "head"},
    "ulsan_special_education": {"institution": "예시학교", "start_date": "2019-03-01", "end_date": "2019-03-31", "variant": "integrated_class"},
    "ulsan_dispatch": {"institution": "예시기관", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "ulsan_itinerant": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "ulsan_designated_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "ulsan_certificate": {"label": "컴퓨터활용능력 1급", "event_date": "2010-05-01", "variant": "level_1"},
    "ulsan_youth": {"institution": "예시학교", "start_date": "2019-03-01", "end_date": "2019-03-31"},
    "ulsan_teaching_contest": {"label": "학습지도연구대회", "event_date": "2014-10-01", "variant": "grade_1"},
    "ulsan_student_club": {"institution": "예시학교", "start_date": "2019-03-01", "end_date": "2019-03-31"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "ulsan_island_remote": "0.019", "ulsan_special_condition": "0.012", "ulsan_leadership": "0.021",
    "ulsan_special_education": "0.0053", "ulsan_dispatch": "0.01", "ulsan_itinerant": "0.005",
    "ulsan_designated_school": "0.01", "ulsan_certificate": "0.5", "ulsan_youth": "0.003",
    "ulsan_teaching_contest": "0.1", "ulsan_student_club": "0.003",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="ulsan")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="ulsan")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("ulsan").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class UlsanCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("ulsan")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("ulsan", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("ulsan")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("9.71")})
        # 청소년단체·학습지도연구대회·교육활동은 합하여 0.3
        items = rules.ITEM_BY_CODE
        self.assertEqual(sum(item["max_score"] for code, item in items.items() if code.startswith("ulsan_")) - Decimal("0.6"), limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("ulsan_island_remote", 0, [("grade_ga", 1990), ("grade_na", 1990), ("grade_da", 2020), ("grade_ra", 1990), ("soho_new", 2022), ("hansen_school", 2008), ("hansen_class", 2008)]),
            ("ulsan_special_condition", 0, [("rural", 2005), ("grade_ga", 2006), ("grade_na", 2015), ("grade_na", 2016)]),
            ("ulsan_special_education", 0, [("special_school", 2006), ("special_class", 2006), ("integrated_class", 2019)]),
            ("ulsan_dispatch", 0, [("", 2019), ("", 2020)]),
            ("ulsan_itinerant", 0, [("", 2015), ("", 2016)]),
            ("ulsan_youth", 0, [("", 2015), ("", 2016)]),
        ]
        for code, table, variants in cases:
            rows = get_ruleset("ulsan").ITEM_BY_CODE[code]["rate_guide"]["tables"][table]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="ulsan"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="ulsan"), Decimal(row[-1]))


class UlsanCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="ulsan")
        self.assertEqual({code: summary["items"][code] for code in EXPECTED},
                         {code: Decimal(value) for code, value in EXPECTED.items()})
        self.assertEqual(summary["total"], sum(Decimal(value) for value in EXPECTED.values()))

    def test_hansen_school_and_class_start_on_different_dates(self):
        # 처리요령 5·26쪽: 학교는 1967.3.1., 학급은 1972.3.1.부터 2008.12.31.까지
        code = "ulsan_island_remote"
        year_1970 = (date(1970, 3, 1), date(1971, 2, 28))
        self.assertEqual(item_score(code, record(code, "hansen_school", *year_1970)), Decimal("0.252"))
        self.assertEqual(item_score(code, record(code, "hansen_class", *year_1970)), 0)
        self.assertEqual(item_score(code, record(code, "hansen_class", date(1971, 3, 1), date(1973, 2, 28))), Decimal("0.252"))
        self.assertEqual(item_score(code, record(code, "hansen_class", date(2009, 1, 1), date(2009, 12, 31))), 0)
        saved = record(code, "hansen", *year_1970)
        self.assertEqual(item_score(code, saved), Decimal("0.252"))
        marked = mark_selected_records([saved], code, region_code="ulsan")
        self.assertIn("구분을 다시 선택", marked[0].rule_notice)
        choices = dict(get_ruleset("ulsan").ITEM_BY_CODE[code]["fields"]["variant"]["choices"])
        self.assertNotIn("hansen", choices)

    def test_career_example_printed_in_the_manual(self):
        # 처리요령 14쪽 예시: 군 의무복무를 포함하여 가경력 20년이면 만점
        self.assertEqual(item_score(
            "career_history",
            record("career_history", "base_ga", date(2012, 3, 1), date(2027, 2, 28)),
            record("career_history", "excess_ga", date(2007, 3, 1), date(2012, 2, 29)),
        ), Decimal("70"))

    def test_full_career_and_days_after_assessment(self):
        records = [
            record("career_history", "base_ga", date(2012, 3, 1), date(2028, 2, 29)),
            record("career_history", "excess_ga", date(2007, 3, 1), date(2012, 2, 29)),
        ]
        self.assertEqual(item_score("career_history", *records), Decimal("70"))
        self.assertIn("평정 기준일", notices("career_history", records[0])[0])

    def test_work_uses_best_three_of_2022_to_2026(self):
        code = "work_performance"
        records = [record(code, year=str(year), value=str(value)) for year, value in
                   [(2021, 100), (2022, 90), (2023, 91), (2024, 92), (2025, 93), (2026, 96)]]
        self.assertEqual(item_score(code, *records), Decimal("93.69"))
        self.assertIn("2022~2026학년도", notices(code, *records)[0])

    def test_qualification_floor_and_exclusion(self):
        for raw, expected in [("59", "0"), ("60", "8.5"), ("79", "8.5"), ("80", "8.5"), ("90", "8.75"), ("100", "9")]:
            with self.subTest(raw=raw):
                self.assertEqual(item_score("training_qualification", record("training_qualification", value=raw)), Decimal(expected))

    def test_job_training_conversion_and_window(self):
        code = "training_job"
        def course(day, value):
            return record(code, event=day, value=value, extra_value="60")
        for value, expected in [("95.01", "6"), ("95", "5.7"), ("90", "5.4"), ("85", "5.1"), ("80", "5.1"), ("79.99", "4.8"), ("60", "4.8"), ("59.99", "0")]:
            self.assertEqual(item_score(code, course(date(2026, 5, 1), value)), Decimal(expected))
        courses = [course(date(2020 + index, 5, 1), value) for index, value in enumerate(["96", "92", "88", "80"])]
        for count, expected in [(1, "6"), (2, "12"), (3, "18"), (4, "18")]:
            self.assertEqual(item_score(code, *courses[:count]), Decimal(expected))
        for day, valid in [("2017-02-28", False), ("2017-03-01", True), ("2027-02-28", True), ("2027-03-01", False)]:
            self.assertEqual(form_for(code, event_date=day).is_valid(), valid)
            self.assertEqual(item_score(code, course(date.fromisoformat(day), "96")) > 0, valid)

    def test_research_one_award_per_school_year_and_one_degree(self):
        code = "training_research"
        records = [
            record(code, "research_1_5", event=date(2024, 4, 1)), record(code, "research_0_75", event=date(2025, 2, 28)),
            record(code, "research_0_75", event=date(2025, 3, 1)),
        ]
        self.assertEqual(item_score(code, *records), Decimal("2.25"))
        self.assertEqual([bool(text) for text in notices(code, *records)], [False, True, False])
        self.assertEqual(item_score(code, record(code, "score_1_5"), record(code, "score_1")), Decimal("1.5"))
        self.assertEqual(item_score(code, record(code, "early_master_1_5"), record(code, "early_master_1")), Decimal("2.5"))

    def test_research_years_follow_the_transition_to_school_years(self):
        code = "training_research"
        def award(day):
            return record(code, "research_1", event=day)
        self.assertEqual(item_score(code, award(date(2015, 2, 1)), award(date(2015, 12, 31))), Decimal("1"))
        self.assertEqual(item_score(code, award(date(2016, 1, 1)), award(date(2017, 2, 28))), Decimal("1"))
        self.assertEqual(item_score(code, award(date(2015, 12, 31)), award(date(2016, 1, 1))), Decimal("2"))
        self.assertEqual(item_score(code, award(date(2017, 2, 28)), award(date(2017, 3, 1))), Decimal("2"))

    def test_training_total_is_rounded_to_three_places(self):
        qualification = record("training_qualification", value="92.35")
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="ulsan")
        self.assertEqual(summary["total"], Decimal("8.809"))

    def test_training_credit_is_four_credits_a_year_and_one_point(self):
        code = "common_training_credit"
        credits = [record(code, year=str(year), value="6") for year in range(2010, 2027)]
        self.assertEqual(item_score(code, credits[0], record(code, year="2010", value="4")), Decimal("0.08"))
        self.assertEqual(item_score(code, *credits[:3]), Decimal("0.24"))
        self.assertEqual(item_score(code, *credits), Decimal("1"))
        self.assertEqual(item_score(code, record(code, year="2025", value="-10")), Decimal("0"))

    def test_school_violence_counts_each_year_once(self):
        code = "common_school_violence"
        self.assertEqual(item_score(code, record(code, year="2026"), record(code, year="2026"), record(code, year="2025")), Decimal("0.2"))
        self.assertEqual(item_score(code, record(code, year="2027")), Decimal("0"))

    def test_qualification_scores_printed_in_the_manual(self):
        for raw, expected in [("99", "8.975"), ("92", "8.8"), ("81", "8.525"), ("80", "8.5")]:
            self.assertEqual(item_score("training_qualification", record("training_qualification", value=raw)), Decimal(expected))

    def test_leadership_excess_after_1_75_points(self):
        code = "ulsan_leadership"
        def period(start, end, variant="head"):
            return record(code, variant, start, end)
        first = period(date(2012, 3, 1), date(2020, 2, 29))
        self.assertEqual(item_score(code, first), Decimal("1.75"))
        # 108쪽 평정표 예시: 초과 경력 12개월은 0.0636점
        self.assertEqual(item_score(code, first, period(date(2026, 3, 1), date(2027, 2, 28))), Decimal("1.8136"))
        self.assertEqual(item_score(code, first, period(date(2020, 3, 1), date(2027, 2, 28))), Decimal("2.15"))
        # 교육전문직원 경력은 기본 점수를 채우지만 초과 경력이 되지 않음
        self.assertEqual(item_score(code, first, period(date(2020, 3, 1), date(2027, 2, 28), "specialist")), Decimal("1.75"))
        # 5년 1.26점 뒤 2020.3.1.부터 23개월 10일로 1.75점을 채우고 남은 12개월 20일이 초과 경력
        self.assertEqual(item_score(code, period(date(2015, 3, 1), date(2020, 2, 29)), period(date(2020, 3, 1), date(2023, 2, 28))), Decimal("1.8172"))

    def test_special_condition_shares_1_26_with_new_transfer_island(self):
        island = record("ulsan_island_remote", "soho_new", date(2021, 3, 1), date(2026, 2, 28))
        school = record("ulsan_special_condition", "grade_ga", date(2010, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({island.item_code: [island], school.item_code: [school]}, region_code="ulsan")
        self.assertEqual(summary["items"]["ulsan_island_remote"], Decimal("1.14"))
        self.assertEqual(summary["items"]["ulsan_special_condition"], Decimal("0.12"))
        old = record("ulsan_island_remote", "grade_da", date(2010, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({old.item_code: [old], school.item_code: [school]}, region_code="ulsan")
        self.assertEqual(summary["total"], Decimal("2.76"))

    def test_rate_changes_and_dispatch_combined_limit(self):
        across = record("ulsan_special_condition", "grade_na", date(2015, 3, 1), date(2017, 2, 28))
        self.assertEqual(item_score(across.item_code, across), Decimal("0.264"))
        dispatch = record("ulsan_dispatch", "", date(2017, 3, 1), date(2023, 2, 28))
        self.assertEqual(item_score(dispatch.item_code, dispatch), Decimal("1"))
        foreign = record("common_foreign_institution", "", date(2010, 3, 1), date(2013, 2, 28))
        summary = score_summary_from_records({dispatch.item_code: [dispatch], foreign.item_code: [foreign]}, region_code="ulsan")
        self.assertEqual((summary["items"]["ulsan_dispatch"], summary["total"]), (Decimal("0.5"), Decimal("1")))

    def test_research_schools_share_1_25(self):
        common = record("common_research_school", "", date(2022, 3, 1), date(2026, 2, 28))
        local = record("ulsan_designated_school", "", date(2015, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({common.item_code: [common], local.item_code: [local]}, region_code="ulsan")
        self.assertEqual(summary["items"]["ulsan_designated_school"], Decimal("0.386"))
        self.assertEqual(summary["total"], Decimal("1.25"))

    def test_best_certificate_only(self):
        code = "ulsan_certificate"
        records = [record(code, "level_2"), record(code, "level_1")]
        self.assertEqual(item_score(code, *records), Decimal("0.5"))
        self.assertEqual([bool(text) for text in notices(code, *records)], [True, False])

    def test_contest_rates_years_and_combined_limit(self):
        code = "ulsan_teaching_contest"
        def award(day, grade="grade_1"):
            return record(code, grade, event=day)
        self.assertEqual(item_score(code, award(date(2016, 2, 29))), Decimal("0.1"))
        self.assertEqual(item_score(code, award(date(2016, 3, 1))), Decimal("0.05"))
        self.assertEqual(item_score(code, award(date(2019, 3, 1))), Decimal("0"))
        self.assertEqual(item_score(code, award(date(2014, 5, 1)), award(date(2014, 9, 1), "grade_2")), Decimal("0.1"))
        youth = record("ulsan_youth", "", date(2010, 3, 1), date(2021, 2, 28))
        club = record("ulsan_student_club", "", date(2016, 3, 1), date(2021, 2, 28))
        self.assertEqual(item_score("ulsan_youth", youth), Decimal("0.3"))
        youth = record("ulsan_youth", "", date(2014, 3, 1), date(2016, 2, 29))
        summary = score_summary_from_records({
            "ulsan_youth": [youth], code: [award(date(2014, 5, 1)), award(date(2015, 5, 1))], "ulsan_student_club": [club],
        }, region_code="ulsan")
        self.assertEqual([summary["items"][name] for name in ("ulsan_youth", code, "ulsan_student_club")],
                         [Decimal("0.048"), Decimal("0.2"), Decimal("0.052")])

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("ulsan_island_remote", {"variant": "soho_new", "start_date": "2020-03-01", "end_date": "2021-02-28"}),
            ("ulsan_special_condition", {"variant": "rural", "start_date": "2006-03-01", "end_date": "2007-02-28"}),
            ("ulsan_special_education", {"start_date": "2020-03-01", "end_date": "2021-02-28"}),
            ("ulsan_youth", {"start_date": "2021-03-01", "end_date": "2022-02-28"}),
            ("ulsan_teaching_contest", {"event_date": "2019-03-01"}),
            ("work_performance", {"year": "2021"}), ("work_performance", {"value": "101"}),
            ("common_training_credit", {"value": "-1"}), ("training_job", {"extra_value": "59"}),
        ]:
            with self.subTest(code=code, overrides=overrides):
                self.assertFalse(form_for(code, **overrides).is_valid())

    def test_broken_saved_values_do_not_stop_the_calculation(self):
        for code in EXAMPLES:
            with self.subTest(code=code):
                broken = record(code, "unknown", year="x", value="x")
                item_score(code, broken)
                notices(code, broken)


class UlsanScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ulsan-user")
        Profile.objects.create(user=self.user, primary_region="ulsan", area="ulsan")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("ulsan").ITEM_BY_CODE[code]
                self.assertTemplateUsed(response, "calc/new/region_score_item.html")
                self.assertContains(response, item["formula"])
                self.assertNotContains(response, "전남")
                for check in item.get("manual_checks", []):
                    self.assertContains(response, check)
                self.assertEqual("research-score-guide" in response.content.decode(), "rate_guide" in item)
                self.assertRedirects(self.client.post(url, data), url, fetch_redirect_response=False)
                saved = ScoreRecord.objects.get(user=self.user, item_code=code)
                edit = reverse("calc:edit_score_record", args=[code, saved.id])
                self.assertContains(self.client.get(edit), "수정 내용 저장")
                self.assertRedirects(self.client.post(edit, {**data, "memo": "수정 확인"}), url, fetch_redirect_response=False)
                self.assertContains(self.client.get(url), "수정 확인")
                self.client.post(reverse("calc:delete_score_record", args=[saved.id]))
        self.assertFalse(ScoreRecord.objects.exists())

    def test_overview_pages(self):
        self.client.force_login(self.user)
        for name in ("dashboard", "score_index", "records", "resources", "region_select"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f"calc:{name}")).status_code, 200)
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 9.71<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2027년도 초등 교육공무원승진규정에 따른 사무처리요령")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="ulsan")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "ulsan", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.ulsan.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.ulsan.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
