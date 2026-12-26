"""Jeonbuk 2027 rules, checked against the 2027 유·초등 교육공무원 인사업무처리요령."""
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
    "jeonbuk_head": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "jeonbuk_specialist": {"institution": "예시교육지원청", "start_date": "2010-03-01", "end_date": "2010-03-31"},
    "jeonbuk_island_remote": {"institution": "예시분교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_ra"},
    "jeonbuk_rural": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "town"},
    "jeonbuk_school_size": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "size_43"},
    "jeonbuk_homeroom": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "jeonbuk_special_education": {"institution": "예시학교", "start_date": "2008-03-01", "end_date": "2008-03-31", "variant": "special_class"},
    "jeonbuk_designated_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "jeonbuk_certificate": {"label": "컴퓨터활용능력 1급", "event_date": "2010-05-01", "variant": "level_1"},
    "jeonbuk_teaching_practice": {"institution": "예시학교", "year": "2026", "value": "12"},
    "jeonbuk_youth": {"institution": "예시학교", "year": "2017"},
    "jeonbuk_sports_guidance": {"label": "전국소년체육대회", "event_date": "2024-10-01", "variant": "rank_1"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "jeonbuk_head": "0.018", "jeonbuk_specialist": "0.021", "jeonbuk_island_remote": "0.023",
    "jeonbuk_rural": "0.015", "jeonbuk_school_size": "0.012", "jeonbuk_homeroom": "0.002",
    "jeonbuk_special_education": "0.0105", "jeonbuk_designated_school": "0.008", "jeonbuk_certificate": "0.3",
    "jeonbuk_teaching_practice": "0.09", "jeonbuk_youth": "0.025", "jeonbuk_sports_guidance": "0.144",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="jeonbuk")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="jeonbuk")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("jeonbuk").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class JeonbukCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("jeonbuk")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("jeonbuk", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("jeonbuk")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("8.34")})
        # 도서·벽지, 농어촌, 그 밖의 공립학교(2.7+2.5+2)는 합하여 3, 교육실습과 청소년단체는 합하여 0.2
        items = rules.ITEM_BY_CODE
        self.assertEqual(sum(item["max_score"] for code, item in items.items() if code.startswith("jeonbuk_")) - Decimal("4.4"), limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("jeonbuk_island_remote", 0, [("grade_ga", 1990), ("grade_na", 1990), ("grade_da", 1990), ("grade_ra", 2026)]),
            ("jeonbuk_rural", 0, [("town", 1996), ("city", 2026)]),
            ("jeonbuk_school_size", 0, [("size_20", 2024), ("size_30", 2025), ("size_42", 2025), ("size_43", 2026)]),
            ("jeonbuk_special_education", 0, [("hansen", 2011), ("special_school", 2008), ("special_class", 1994), ("special_class", 1995), ("special_class_new", 1995)]),
        ]
        for code, table, variants in cases:
            rows = get_ruleset("jeonbuk").ITEM_BY_CODE[code]["rate_guide"]["tables"][table]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="jeonbuk"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="jeonbuk"), Decimal(row[-1]))


class JeonbukCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="jeonbuk")
        self.assertEqual({code: summary["items"][code] for code in EXPECTED},
                         {code: Decimal(value) for code, value in EXPECTED.items()})
        self.assertEqual(summary["total"], sum(Decimal(value) for value in EXPECTED.values()))

    def test_full_basic_and_excess_career(self):
        # 처리요령 259쪽의 기본·초과 평정기간을 모두 가경력으로 채우면 만점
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

    def test_training_total_drops_the_fourth_decimal_place(self):
        qualification = record("training_qualification", value="92.35")
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="jeonbuk")
        self.assertEqual(summary["total"], Decimal("8.808"))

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

    def test_head_and_specialist_limits_for_periods_to_1997(self):
        old = (date(1985, 3, 1), date(1997, 12, 31))
        self.assertEqual(item_score("jeonbuk_head", record("jeonbuk_head", "", *old)), Decimal("1.08"))
        self.assertEqual(item_score("jeonbuk_head", record("jeonbuk_head", "", *old), record("jeonbuk_head", "", date(1998, 1, 1), date(1998, 12, 31))), Decimal("1.296"))
        self.assertEqual(item_score("jeonbuk_specialist", record("jeonbuk_specialist", "", *old)), Decimal("0.756"))
        self.assertEqual(item_score("jeonbuk_specialist", record("jeonbuk_specialist", "", date(2005, 3, 1), date(2015, 2, 28))), Decimal("1"))

    def test_head_teacher_shares_two_points_with_school_violence(self):
        violence = [record("common_school_violence", year=str(year)) for year in range(2017, 2027)]
        head = record("jeonbuk_head", "", date(2010, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({"common_school_violence": violence, head.item_code: [head]}, region_code="jeonbuk")
        self.assertEqual((summary["items"]["common_school_violence"], summary["items"]["jeonbuk_head"]), (Decimal("1"), Decimal("1")))
        summary = score_summary_from_records({"common_school_violence": violence[:5], head.item_code: [head]}, region_code="jeonbuk")
        self.assertEqual(summary["total"], Decimal("2"))

    def test_rural_limits_by_the_time_points_were_earned(self):
        code = "jeonbuk_rural"
        def period(start, end):
            return record(code, "town", start, end)
        since_2026 = period(date(2026, 3, 1), date(2027, 2, 28))
        self.assertEqual(item_score(code, period(date(1998, 3, 1), date(2014, 2, 28))), Decimal("2.3"))
        self.assertEqual(item_score(code, period(date(1998, 3, 1), date(2026, 2, 28))), Decimal("2.5"))
        # 이미 1.25점을 넘으면 2026.3.1. 이후 경력은 더하지 않음
        ten_years = period(date(2016, 3, 1), date(2026, 2, 28))
        self.assertEqual(item_score(code, ten_years, since_2026), Decimal("1.8"))
        # 6년 1.08점에 1년 0.18점을 더하면 1.26점이지만 상한 1.25점
        self.assertEqual(item_score(code, period(date(2020, 3, 1), date(2026, 2, 28)), since_2026), Decimal("1.25"))
        self.assertEqual(item_score(code, since_2026), Decimal("0.18"))

    def test_location_items_share_three_points(self):
        island = record("jeonbuk_island_remote", "grade_na", date(2000, 3, 1), date(2004, 2, 29))
        rural = record("jeonbuk_rural", "town", date(2015, 3, 1), date(2020, 2, 29))
        size = record("jeonbuk_school_size", "size_43", date(2024, 3, 1), date(2027, 2, 28))
        summary = score_summary_from_records({entry.item_code: [entry] for entry in (island, rural, size)}, region_code="jeonbuk")
        self.assertEqual([summary["items"][entry.item_code] for entry in (island, rural, size)],
                         [Decimal("2.16"), Decimal("0.84"), Decimal("0")])

    def test_research_schools_share_one_point(self):
        common = record("common_research_school", "", date(2022, 3, 1), date(2026, 2, 28))
        local = record("jeonbuk_designated_school", "", date(2010, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({common.item_code: [common], local.item_code: [local]}, region_code="jeonbuk")
        self.assertEqual((summary["items"]["jeonbuk_designated_school"], summary["total"]), (Decimal("0.136"), Decimal("1")))

    def test_practice_and_youth_share_0_2(self):
        def practice(year, months):
            return record("jeonbuk_teaching_practice", year=str(year), value=str(months))
        self.assertEqual(item_score("jeonbuk_teaching_practice", practice(2025, 6)), Decimal("0.045"))
        self.assertEqual(item_score("jeonbuk_teaching_practice", practice(2025, 6), practice(2025, 12)), Decimal("0.09"))
        youth = [record("jeonbuk_youth", year=str(year)) for year in (2013, 2014, 2015, 2015, 2018)]
        self.assertEqual(item_score("jeonbuk_youth", *youth), Decimal("0.075"))
        summary = score_summary_from_records({
            "jeonbuk_teaching_practice": [practice(2025, 12), practice(2026, 12)], "jeonbuk_youth": youth}, region_code="jeonbuk")
        self.assertEqual((summary["items"]["jeonbuk_youth"], summary["total"]), (Decimal("0.02"), Decimal("0.2")))

    def test_best_certificate_and_yearly_sports_award(self):
        code = "jeonbuk_certificate"
        records = [record(code, "level_2"), record(code, "level_1")]
        self.assertEqual(item_score(code, *records), Decimal("0.3"))
        self.assertEqual([bool(text) for text in notices(code, *records)], [True, False])
        code = "jeonbuk_sports_guidance"
        awards = [record(code, "rank_2", event=date(2024, 5, 1)), record(code, "rank_1", event=date(2025, 2, 1)), record(code, "rank_3", event=date(2025, 5, 1))]
        self.assertEqual(item_score(code, *awards), Decimal("0.244"))
        self.assertEqual([bool(text) for text in notices(code, *awards)], [True, False, False])

    def test_one_job_training_a_year(self):
        code = "training_job"
        courses = [record(code, event=day, value=value, extra_value="60") for day, value in
                   [(date(2024, 5, 1), "96"), (date(2025, 1, 5), "92"), (date(2025, 5, 1), "88")]]
        self.assertEqual(item_score(code, *courses), Decimal("12"))
        self.assertEqual([bool(text) for text in notices(code, *courses)], [False, True, False])

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("jeonbuk_school_size", {"start_date": "2023-03-01", "end_date": "2024-02-29"}),
            ("jeonbuk_homeroom", {"start_date": "2023-03-01", "end_date": "2024-02-29"}),
            ("jeonbuk_rural", {"variant": "city", "start_date": "2002-03-01", "end_date": "2002-12-31"}),
            ("jeonbuk_special_education", {"start_date": "2009-03-01", "end_date": "2010-02-28"}),
            ("jeonbuk_youth", {"year": "2018"}), ("jeonbuk_teaching_practice", {"value": "13"}),
            ("jeonbuk_sports_guidance", {"event_date": "2003-05-01"}),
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


class JeonbukScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="jeonbuk-user")
        Profile.objects.create(user=self.user, primary_region="jeonbuk", area="jeonbuk")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("jeonbuk").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 8.34<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2027 전북 유·초등 교육공무원 인사업무처리요령")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="jeonbuk")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "jeonbuk", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.jeonbuk.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.jeonbuk.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
