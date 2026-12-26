"""Jeju 2027 rules, checked against the 2026 평정업무 및 전보내신서 작성 요령."""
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
    "jeju_head": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "jeju_specialist": {"institution": "예시교육지원청", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "jeju_island_remote": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "jeju_d"},
    "jeju_special_education": {"institution": "예시센터", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "support_center"},
    "jeju_designated_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "jeju_activity": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "gifted"},
    "jeju_children": {"variant": "three"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "jeju_head": "0.021", "jeju_specialist": "0.021", "jeju_island_remote": "0.009", "jeju_special_education": "0.012",
    "jeju_designated_school": "0.01", "jeju_activity": "0.01", "jeju_children": "0.002",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="jeju")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="jeju")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("jeju").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class JejuCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("jeju")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("jeju", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("jeju")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("7.756")})
        # 도서·벽지와 한센병·특수교육(1.75+0.75)은 합하여 2
        items = rules.ITEM_BY_CODE
        self.assertEqual(sum(item["max_score"] for code, item in items.items() if code.startswith("jeju_")) - Decimal("0.5"), limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("jeju_island_remote", 0, [("jeju_a", 1999), ("jeju_a", 2012), ("jeju_a", 2015), ("jeju_a", 2022), ("jeju_b", 1999), ("jeju_b", 2012), ("jeju_b", 2015), ("jeju_b", 2022), ("jeju_c", 1999), ("jeju_c", 2012), ("jeju_c", 2015), ("jeju_c", 2022), ("jeju_d", 1999), ("jeju_d", 2012), ("jeju_d", 2015), ("jeju_d", 2022), ("jeju_e", 2005)]),
            ("jeju_island_remote", 1, [("other_ga", 1999), ("other_ga", 2015), ("other_ga", 2022), ("other_na", 1999), ("other_na", 2015), ("other_na", 2022), ("other_da", 1999), ("other_da", 2015), ("other_da", 2022), ("other_ra", 1999), ("other_ra", 2015), ("other_ra", 2022)]),
            ("jeju_island_remote", 2, [("old_gap", 1980), ("old_eul", 1980), ("old_byeong", 1980), ("grade_ga", 1990), ("grade_na", 1990), ("grade_da", 1990), ("grade_ra", 1990)]),
            ("jeju_special_education", 0, [("hansen", 2010), ("hansen", 2012), ("hansen", 2020), ("special_school", 2010), ("special_school", 2012), ("special_school", 2015), ("special_class", 1994), ("special_class", 1995), ("inclusive", 2012), ("special_class", 2015), ("support_center", 2010), ("support_center", 2012), ("support_center", 2020)]),
            ("jeju_activity", 0, [("practice_partner", 2003), ("practice_substitute", 2003), ("concurrent", 2001), ("gifted", 2002), ("supervision_material", 2002), ("hospital_school", 2011), ("class_support", 2017), ("best_english", 2017), ("fixed_term_researcher", 2025)]),
        ]
        for code, table, variants in cases:
            rows = get_ruleset("jeju").ITEM_BY_CODE[code]["rate_guide"]["tables"][table]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="jeju"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="jeju"), Decimal(row[-1]))


class JejuCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="jeju")
        self.assertEqual({code: summary["items"][code] for code in EXPECTED},
                         {code: Decimal(value) for code, value in EXPECTED.items()})
        self.assertEqual(summary["total"], sum(Decimal(value) for value in EXPECTED.values()))

    def test_full_basic_and_excess_career(self):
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
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="jeju")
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

    def test_head_limits_follow_each_period(self):
        code = "jeju_head"
        old = record(code, "", date(1988, 1, 1), date(1997, 12, 31))
        middle = record(code, "", date(1998, 1, 1), date(2012, 12, 31))
        recent = record(code, "", date(2013, 3, 1), date(2013, 12, 31))
        self.assertEqual(item_score(code, old), Decimal("1.25"))
        self.assertEqual(item_score(code, old, middle), Decimal("1.75"))
        self.assertEqual(item_score(code, old, middle, recent), Decimal("1.96"))
        self.assertEqual(item_score(code, record(code, "", date(2013, 3, 1), date(2027, 2, 28))), Decimal("2"))

    def test_island_and_special_education_share_two_points(self):
        island = record("jeju_island_remote", "jeju_a", date(2000, 3, 1), date(2005, 2, 28))
        special = record("jeju_special_education", "special_school", date(2006, 3, 1), date(2010, 2, 28))
        self.assertEqual(item_score(island.item_code, island), Decimal("1.75"))
        self.assertEqual(item_score(special.item_code, special), Decimal("0.75"))
        summary = score_summary_from_records({island.item_code: [island], special.item_code: [special]}, region_code="jeju")
        self.assertEqual((summary["items"]["jeju_special_education"], summary["total"]), (Decimal("0.25"), Decimal("2")))

    def test_special_class_transition_in_1994(self):
        code = "jeju_special_education"
        self.assertEqual(item_score(code, record(code, "special_class", date(1994, 3, 1), date(1995, 4, 30))), Decimal("0.273"))
        self.assertEqual(item_score(code, record(code, "special_class", date(1994, 10, 1), date(1995, 4, 30))), Decimal("0.0735"))

    def test_research_schools_share_1_25_points(self):
        common = record("common_research_school", "", date(2015, 3, 1), date(2021, 2, 28))
        local = record("jeju_designated_school", "", date(2005, 3, 1), date(2010, 2, 28))
        summary = score_summary_from_records({common.item_code: [common], local.item_code: [local]}, region_code="jeju")
        self.assertEqual((summary["items"]["jeju_designated_school"], summary["total"]), (Decimal("0.25"), Decimal("1.25")))

    def test_activity_limits(self):
        code = "jeju_activity"
        partner = record(code, "practice_partner", date(2010, 3, 1), date(2014, 2, 28))
        # 2011.12.31.까지 22개월, 2012.1.~2.은 2개월, 그 뒤 두 학년도는 6개월씩
        self.assertEqual(item_score(code, partner), Decimal("0.36"))
        halves = [record(code, "practice_partner", date(2025, 3, 1), date(2025, 8, 31)),
                  record(code, "practice_partner", date(2025, 9, 1), date(2026, 2, 28))]
        self.assertEqual(item_score(code, *halves), Decimal("0.06"))
        gifted = record(code, "gifted", date(2010, 3, 1), date(2020, 2, 29))
        self.assertEqual(item_score(code, gifted), Decimal("0.75"))
        self.assertEqual(item_score(code, gifted, record(code, "best_english", date(2020, 3, 1), date(2027, 2, 28))), Decimal("1.25"))
        self.assertEqual(item_score(code, record(code, "supervision_material", date(2020, 3, 1), date(2021, 2, 28))), Decimal("0.12"))

    def test_best_children_record_only(self):
        code = "jeju_children"
        records = [record(code, "three"), record(code, "five_or_more")]
        self.assertEqual(item_score(code, *records), Decimal("0.006"))
        self.assertEqual([bool(text) for text in notices(code, *records)], [True, False])

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("jeju_island_remote", {"variant": "jeju_e", "start_date": "2012-03-01", "end_date": "2013-02-28"}),
            ("jeju_special_education", {"variant": "special_school", "start_date": "2016-03-01", "end_date": "2017-02-28"}),
            ("jeju_activity", {"variant": "best_english", "start_date": "2016-03-01", "end_date": "2017-02-28"}),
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


class JejuScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="jeju-user")
        Profile.objects.create(user=self.user, primary_region="jeju", area="jeju")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("jeju").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 7.756<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2026 평정업무 및 전보내신서 작성 요령")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="jeju")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "jeju", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.jeju.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.jeju.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
