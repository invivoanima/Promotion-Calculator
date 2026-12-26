"""Sejong 2027 rules, checked against the 2027학년도 교육공무원 인사업무 처리요령."""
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
    "sejong_designated_research": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "designated"},
    "sejong_leadership": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "sejong_island_remote": {"institution": "예시학교", "start_date": "2014-03-01", "end_date": "2014-03-31", "variant": "sejong_ga"},
    "sejong_rural": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_ga"},
    "sejong_capacity_training": {"label": "예시연수", "year": "2014", "variant": "offline", "value": "2"},
    "sejong_neulbeot": {"institution": "세종늘벗학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "sejong_practice_contest": {"label": "배움중심수업", "event_date": "2019-11-01", "variant": "grade_1"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "sejong_designated_research": "0.01", "sejong_leadership": "0.021", "sejong_island_remote": "0.125",
    "sejong_rural": "0.02", "sejong_capacity_training": "0.04", "sejong_neulbeot": "0.005", "sejong_practice_contest": "0.3",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="sejong")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="sejong")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("sejong").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class SejongCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("sejong")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("sejong", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("sejong")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("7.17")})
        # 연구학교 1.0 + 보직 1.67 + 도서·벽지와 농어촌 3.5 + 교육력제고 1.0
        items = rules.ITEM_BY_CODE
        self.assertEqual(items["sejong_designated_research"]["max_score"] + items["sejong_leadership"]["max_score"]
                         + items["sejong_rural"]["max_score"] + 1, limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("sejong_designated_research", 0, [("designated", 2020), ("practice_sejong", 2016), ("practice_other", 2015), ("practice_partner", 2015)]),
            ("sejong_island_remote", 0, [("sejong_ga", 2017), ("sejong_na", 2017), ("sejong_da", 2017), ("sejong_ra", 2017)]),
            ("sejong_island_remote", 1, [("other_ga", 2015), ("other_na", 2015), ("other_da", 2015), ("other_ra", 2015)]),
            ("sejong_rural", 0, [("grade_ga", 2013), ("grade_na", 2022), ("grade_da", 2026), ("grade_ra", 2020), ("grade_ra", 2022), ("grade_ra", 2026)]),
        ]
        for code, index, variants in cases:
            rows = get_ruleset("sejong").ITEM_BY_CODE[code]["rate_guide"]["tables"][index]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="sejong"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="sejong"), Decimal(row[-1]))


class SejongCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="sejong")
        self.assertEqual({code: summary["items"][code] for code in EXPECTED},
                         {code: Decimal(value) for code, value in EXPECTED.items()})
        self.assertEqual(summary["total"], sum(Decimal(value) for value in EXPECTED.values()))

    def test_thirty_days_short_of_a_month_count_as_29(self):
        # 처리요령 4쪽의 기간 계산 예시.
        code = "career_history"
        for start, end, expected in [
            (date(2016, 7, 2), date(2016, 12, 31), "2.120"), (date(2016, 7, 3), date(2016, 12, 31), "2.120"),
            (date(2016, 7, 1), date(2016, 12, 31), "2.133"), (date(2016, 2, 1), date(2016, 2, 29), "0.356"),
            (date(2016, 2, 1), date(2016, 2, 28), "0.330"), (date(2015, 3, 1), date(2016, 2, 28), "4.241"),
        ]:
            with self.subTest(start=start, end=end):
                self.assertEqual(item_score(code, record(code, "base_ga", start, end)), Decimal(expected))
        school = record("common_research_school", "", date(2016, 7, 2), date(2016, 12, 31))
        self.assertEqual(item_score("common_research_school", school), Decimal("0.1074"))

    def test_career_example_printed_in_the_manual(self):
        # 처리요령 14쪽 사례 1: 가경력 14년 + 나경력 1년 + 초과 가경력 5년 = 69.7236
        records = [
            record("career_history", "base_ga", date(2015, 3, 1), date(2027, 2, 28)),
            record("career_history", "base_ga", date(2007, 3, 1), date(2009, 2, 28)),
            record("career_history", "base_na", date(2009, 3, 1), date(2010, 2, 28)),
            record("career_history", "excess_ga", date(2002, 3, 1), date(2007, 2, 28)),
        ]
        self.assertEqual(item_score("career_history", *records), Decimal("69.724"))

    def test_work_example_printed_in_the_manual(self):
        # 28쪽: 2025·2023·2022학년도를 34/33/33으로 반영
        code = "work_performance"
        records = [record(code, year=str(year), value=value) for year, value in
                   [(2026, "97.50"), (2025, "99.30"), (2024, "96.16"), (2023, "100"), (2022, "98.67")]]
        self.assertEqual(item_score(code, *records), Decimal("99.323"))
        marked = mark_selected_records(records, code, region_code="sejong")
        self.assertEqual([entry.score_weight_percent for entry in marked], [None, 34, None, 33, 33])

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
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="sejong")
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

    def test_leadership_first_and_next_five_years(self):
        code = "sejong_leadership"
        def period(start, end):
            return record(code, "", start, end)
        self.assertEqual(item_score(code, period(date(2010, 3, 1), date(2013, 12, 31))), Decimal("0.252"))
        self.assertEqual(item_score(code, period(date(2015, 3, 1), date(2020, 2, 29))), Decimal("1.25"))
        first, second = period(date(2014, 3, 1), date(2018, 2, 28)), period(date(2020, 3, 1), date(2023, 2, 28))
        self.assertEqual(item_score(code, first, second), Decimal("1.418"))
        self.assertEqual(item_score(code, second, first), Decimal("1.418"))
        self.assertEqual(item_score(code, period(date(2013, 3, 1), date(2027, 2, 28))), Decimal("1.67"))

    def test_island_remote_rates_dates_and_limits(self):
        code = "sejong_island_remote"
        self.assertEqual(item_score(code, record(code, "sejong_ga", date(2016, 3, 1), date(2019, 2, 28))), Decimal("2"))
        self.assertEqual(item_score(code, record(code, "sejong_ra", date(2017, 3, 1), date(2019, 2, 28))), Decimal("0.456"))
        outside = record(code, "other_ga", date(2012, 1, 1), date(2016, 12, 31))
        self.assertEqual(item_score(code, outside), Decimal("1.4"))
        self.assertIn("2015.12.31.", notices(code, outside)[0])

    def test_rural_grade_ra_rate_changes_and_combined_limit(self):
        code = "sejong_rural"
        across = record(code, "grade_ra", date(2020, 3, 1), date(2024, 2, 29))
        self.assertEqual(item_score(code, across), Decimal("0.552"))
        rural = record(code, "grade_ga", date(2013, 3, 1), date(2027, 2, 28))
        island = record("sejong_island_remote", "sejong_na", date(2015, 3, 1), date(2016, 2, 29))
        summary = score_summary_from_records({code: [rural], island.item_code: [island]}, region_code="sejong")
        self.assertEqual(summary["items"]["sejong_island_remote"], Decimal("1.152"))
        self.assertEqual(summary["items"][code], Decimal("2.348"))
        self.assertEqual(summary["total"], Decimal("3.5"))

    def test_capacity_training_limits_by_year_and_kind(self):
        code = "sejong_capacity_training"
        def course(year, kind, credits):
            return record(code, kind, year=str(year), value=str(credits))
        self.assertEqual(item_score(code, course(2014, "online", 3), course(2014, "online", 3)), Decimal("0.04"))
        self.assertEqual(item_score(code, course(2014, "online", 9), course(2014, "offline", 9)), Decimal("0.08"))
        self.assertEqual(item_score(code, *[course(year, kind, 9) for year in range(2012, 2017) for kind in ("online", "offline")]), Decimal("0.24"))
        self.assertFalse(form_for(code, value="1.5").is_valid())
        self.assertFalse(form_for(code, year="2016").is_valid())

    def test_contest_one_award_a_year_and_combined_limit(self):
        code = "sejong_practice_contest"
        def award(day, grade="grade_1"):
            return record(code, grade, event=day)
        self.assertEqual(item_score(code, award(date(2019, 5, 1)), award(date(2020, 2, 1), "grade_2")), Decimal("0.3"))
        self.assertEqual([bool(text) for text in notices(code, award(date(2019, 5, 1)), award(date(2020, 2, 1), "grade_2"))], [False, True])
        awards = [award(date(year, 5, 1)) for year in (2017, 2018, 2019)]
        self.assertEqual(item_score(code, *awards), Decimal("0.75"))
        self.assertEqual(item_score(code, award(date(2021, 3, 1))), Decimal("0"))
        neulbeot = record("sejong_neulbeot", "", date(2022, 3, 1), date(2027, 2, 28))
        summary = score_summary_from_records({code: awards, neulbeot.item_code: [neulbeot]}, region_code="sejong")
        self.assertEqual(summary["items"][code], Decimal("0.7"))
        self.assertEqual(summary["total"], Decimal("1"))

    def test_research_schools_share_one_point(self):
        common = record("common_research_school", "", date(2022, 3, 1), date(2026, 2, 28))
        local = record("sejong_designated_research", "designated", date(2015, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({common.item_code: [common], local.item_code: [local]}, region_code="sejong")
        self.assertEqual(summary["items"]["common_research_school"], Decimal("0.864"))
        self.assertEqual(summary["items"]["sejong_designated_research"], Decimal("0.136"))
        self.assertEqual(summary["total"], Decimal("1"))

    def test_highest_regional_total_is_7_17(self):
        full = (date(2013, 3, 1), date(2027, 2, 28))
        records = {
            "sejong_designated_research": [record("sejong_designated_research", "designated", *full)],
            "sejong_leadership": [record("sejong_leadership", "", *full)],
            "sejong_island_remote": [record("sejong_island_remote", "sejong_ga", *full)],
            "sejong_rural": [record("sejong_rural", "grade_ga", *full)],
            "sejong_neulbeot": [record("sejong_neulbeot", "", *full)],
            "sejong_practice_contest": [record("sejong_practice_contest", "grade_1", event=date(year, 5, 1)) for year in (2017, 2018, 2019)],
        }
        self.assertEqual(score_summary_from_records(records, region_code="sejong")["total"], Decimal("7.17"))

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("sejong_leadership", {"start_date": "2011-03-01", "end_date": "2012-02-29"}),
            ("sejong_neulbeot", {"start_date": "2021-03-01", "end_date": "2022-02-28"}),
            ("sejong_island_remote", {"variant": "other_ga", "start_date": "2016-03-01", "end_date": "2017-02-28"}),
            ("sejong_designated_research", {"variant": "practice_partner", "start_date": "2016-03-01", "end_date": "2017-02-28"}),
            ("sejong_practice_contest", {"event_date": "2021-03-01"}),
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


class SejongScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="sejong-user")
        Profile.objects.create(user=self.user, primary_region="sejong", area="sejong")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("sejong").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 7.17<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2027학년도 교육공무원 인사업무 처리요령")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="sejong")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "sejong", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.sejong.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.sejong.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
