"""Gangwon 2027 rules, checked against the 2026 교육공무원 인사실무편람."""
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
    "gangwon_island_remote": {"institution": "예시분교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_ra"},
    "gangwon_rural": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_ra"},
    "gangwon_head": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "gangwon_specialist": {"institution": "예시교육지원청", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "gangwon_hansen_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "gangwon_special_education": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "special_class"},
    "gangwon_designated_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "gangwon_certificate": {"label": "컴퓨터활용능력 1급", "event_date": "2010-05-01", "variant": "level_1"},
    "gangwon_other_career": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "teaching_practice"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "gangwon_island_remote": "0.022", "gangwon_rural": "0.012", "gangwon_head": "0.0135",
    "gangwon_specialist": "0.0135", "gangwon_hansen_school": "0.0135", "gangwon_special_education": "0.003",
    "gangwon_designated_school": "0.01", "gangwon_certificate": "0.47", "gangwon_other_career": "0.0052",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="gangwon")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="gangwon")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("gangwon").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class GangwonCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("gangwon")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("gangwon", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("gangwon")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("9.75")})
        # 도서·벽지와 농어촌학교(2.55+1.44)는 합하여 3.5
        items = rules.ITEM_BY_CODE
        self.assertEqual(sum(item["max_score"] for code, item in items.items() if code.startswith("gangwon_")) - Decimal("0.49"), limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("gangwon_island_remote", 0, [("grade_ga", 1990), ("grade_na", 1999), ("grade_da", 1990), ("grade_ra", 2026)]),
            ("gangwon_rural", 0, [("until_2003", 2003), ("city_town", 2004), ("county_town", 2004), ("county_village", 2004), ("grade_ga", 2005), ("grade_na", 2012), ("grade_da", 2026), ("grade_ra", 2026)]),
            ("gangwon_special_education", 0, [("special_school", 2022), ("special_school", 2023), ("special_class", 1994), ("special_class", 1995), ("special_class", 2023), ("support_center", 2023)]),
            ("gangwon_other_career", 0, [("island_after_cap", 2004), ("island_after_cap", 2005), ("district_research", 2002), ("teaching_practice", 2004), ("youth", 2013), ("youth", 2024), ("acting_academic_head", 2009), ("gifted", 2013), ("invited", 2013), ("neulbom", 2025)]),
        ]
        for code, table, variants in cases:
            rows = get_ruleset("gangwon").ITEM_BY_CODE[code]["rate_guide"]["tables"][table]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="gangwon"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="gangwon"), Decimal(row[-1]))


class GangwonCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="gangwon")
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
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="gangwon")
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

    def test_head_limit_for_periods_to_1997(self):
        code = "gangwon_head"
        old = record(code, "", date(1985, 3, 1), date(1997, 12, 31))
        self.assertEqual(item_score(code, old), Decimal("0.79"))
        self.assertEqual(item_score(code, old, record(code, "", date(1998, 1, 1), date(1998, 12, 31))), Decimal("0.952"))
        self.assertEqual(item_score(code, record(code, "", date(2010, 3, 1), date(2027, 2, 28))), Decimal("1.11"))

    def test_location_items_share_3_5_points(self):
        island = record("gangwon_island_remote", "grade_ga", date(2000, 3, 1), date(2005, 2, 28))
        rural = record("gangwon_rural", "grade_ga", date(2010, 3, 1), date(2020, 2, 29))
        self.assertEqual(item_score(rural.item_code, rural), Decimal("1.44"))
        summary = score_summary_from_records({island.item_code: [island], rural.item_code: [rural]}, region_code="gangwon")
        self.assertEqual((summary["items"]["gangwon_island_remote"], summary["items"]["gangwon_rural"]), (Decimal("2.55"), Decimal("0.95")))

    def test_special_education_rate_changes_and_limits(self):
        code = "gangwon_special_education"
        self.assertEqual(item_score(code, record(code, "special_school", date(2022, 3, 1), date(2024, 2, 29))), Decimal("0.294"))
        self.assertEqual(item_score(code, record(code, "special_class", date(2022, 3, 1), date(2024, 2, 29))), Decimal("0.1176"))
        self.assertEqual(item_score(code, record(code, "support_center", date(2023, 3, 1), date(2027, 2, 28))), Decimal("0.32"))

    def test_research_schools_share_one_point(self):
        common = record("common_research_school", "", date(2022, 3, 1), date(2026, 2, 28))
        local = record("gangwon_designated_school", "", date(2015, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({common.item_code: [common], local.item_code: [local]}, region_code="gangwon")
        self.assertEqual((summary["items"]["gangwon_designated_school"], summary["total"]), (Decimal("0.136"), Decimal("1")))

    def test_other_career_limits(self):
        code = "gangwon_other_career"
        def period(variant, start, end):
            return record(code, variant, start, end)
        practice = period("teaching_practice", date(2010, 3, 1), date(2020, 2, 29))
        research = period("district_research", date(2010, 3, 1), date(2020, 2, 29))
        invited = period("invited", date(2010, 9, 1), date(2014, 2, 28))
        self.assertEqual(item_score(code, practice), Decimal("0.32"))
        self.assertEqual(item_score(code, practice, research), Decimal("0.82"))
        self.assertEqual(item_score(code, practice, research, invited), Decimal("1.3"))
        # 청소년단체는 일 점수가 없음
        self.assertEqual(item_score(code, period("youth", date(2024, 3, 1), date(2024, 4, 15))), Decimal("0.0034"))
        rural = record("gangwon_rural", "grade_ga", date(2015, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({rural.item_code: [rural], code: [invited]}, region_code="gangwon")
        self.assertEqual((summary["items"]["gangwon_rural"], summary["items"][code]), (Decimal("0.96"), Decimal("0")))
        head = record("gangwon_head", "", date(2015, 3, 1), date(2021, 12, 31))
        neulbom = period("neulbom", date(2025, 3, 1), date(2027, 2, 28))
        summary = score_summary_from_records({head.item_code: [head], code: [neulbom]}, region_code="gangwon")
        self.assertEqual((summary["items"][code], summary["total"]), (Decimal("0.003"), Decimal("1.11")))

    def test_best_certificate_only(self):
        code = "gangwon_certificate"
        records = [record(code, "level_2"), record(code, "level_1")]
        self.assertEqual(item_score(code, *records), Decimal("0.47"))
        self.assertEqual([bool(text) for text in notices(code, *records)], [True, False])

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("gangwon_island_remote", {"start_date": "1966-03-01", "end_date": "1967-02-28"}),
            ("gangwon_rural", {"variant": "city_town", "start_date": "2005-03-01", "end_date": "2006-02-28"}),
            ("gangwon_special_education", {"variant": "support_center", "start_date": "2022-03-01", "end_date": "2023-02-28"}),
            ("gangwon_other_career", {"variant": "gifted", "start_date": "2014-03-01", "end_date": "2015-02-28"}),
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


class GangwonScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="gangwon-user")
        Profile.objects.create(user=self.user, primary_region="gangwon", area="gangwon")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("gangwon").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 9.75<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2026 교육공무원 인사실무편람")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="gangwon")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "gangwon", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.gangwon.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.gangwon.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
