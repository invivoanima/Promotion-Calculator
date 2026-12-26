"""Daegu 2027 rules, checked against the 2027 승진후보자 명부 작성 요령(초등)."""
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
    "daegu_head": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "daegu_specialist": {"institution": "예시교육지원청", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "daegu_island_remote": {"institution": "예시학교", "start_date": "1990-03-01", "end_date": "1990-03-31", "variant": "grade_ra"},
    "daegu_hansen_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "daegu_rural": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_ra"},
    "daegu_special_zone": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_ra"},
    "daegu_special_education": {"institution": "예시학교", "start_date": "2003-03-01", "end_date": "2003-03-31", "variant": "special_class"},
    "daegu_designated_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "research"},
    "daegu_certificate": {"label": "컴퓨터활용능력 1급", "event_date": "2010-05-01", "variant": "level_1"},
    "daegu_dispatch": {"institution": "예시센터", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "wee"},
    "daegu_special_career": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_6_homeroom"},
    "daegu_activity_award": {"institution": "예시학교", "year": "2026"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "daegu_head": "0.015", "daegu_specialist": "0.015", "daegu_island_remote": "0.0102", "daegu_hansen_school": "0.01",
    "daegu_rural": "0.034", "daegu_special_zone": "0.013", "daegu_special_education": "0.0075",
    "daegu_designated_school": "0.007", "daegu_certificate": "0.5", "daegu_dispatch": "0.015",
    "daegu_special_career": "0.003", "daegu_activity_award": "0.024",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="daegu")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="daegu")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("daegu").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class DaeguCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("daegu")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("daegu", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("daegu")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("9.99")})
        # 농어촌과 교육특구(1.46+1.46)는 합하여 1.7, 교육활동 우수 0.15는 별정 경력 1.55에 포함
        items = rules.ITEM_BY_CODE
        self.assertEqual(sum(item["max_score"] for code, item in items.items() if code.startswith("daegu_")) - Decimal("1.37"), limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("daegu_island_remote", 0, [("grade_ga", 1990), ("grade_na", 1970), ("grade_da", 1997), ("center_ra", 2010)]),
            ("daegu_rural", 0, [("until_2008", 1996), ("grade_ga", 2009), ("grade_na", 2012), ("grade_da", 2020), ("grade_ra", 2026)]),
            ("daegu_special_zone", 0, [("until_2002", 2002), ("until_2008", 2003), ("grade_ga", 2009), ("grade_na", 2012), ("grade_da", 2020), ("grade_ra", 2026)]),
            ("daegu_special_education", 0, [("special_school", 2003), ("special_class", 2003)]),
            ("daegu_designated_school", 0, [("research", 2020), ("practice_substitute", 2003), ("practice_partner", 2004)]),
            ("daegu_dispatch", 0, [("dispatch", 2002), ("itinerant", 2003), ("special_center", 2016), ("wee", 2020)]),
            ("daegu_special_career", 0, [("welfare_school", 2009), ("school_improvement", 2015), ("school_improvement", 2016), ("rural_whole_school", 2018), ("grade_6_homeroom", 2012), ("youth", 2005), ("future_school", 2016), ("long_service", 2000), ("hub_school", 2025)]),
        ]
        for code, table, variants in cases:
            rows = get_ruleset("daegu").ITEM_BY_CODE[code]["rate_guide"]["tables"][table]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="daegu"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="daegu"), Decimal(row[-1]))


class DaeguCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="daegu")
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
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="daegu")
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

    def test_special_zone_limits_follow_each_period(self):
        code = "daegu_special_zone"
        old = [record(code, "until_2008", date(2003, 1, 1), date(2008, 12, 31)), record(code, "grade_ra", date(2009, 1, 1), date(2012, 2, 29))]
        middle = record(code, "grade_ra", date(2012, 3, 1), date(2016, 2, 29))
        recent = record(code, "grade_ga", date(2016, 3, 1), date(2017, 2, 28))
        self.assertEqual(item_score(code, *old), Decimal("0.84"))
        self.assertEqual(item_score(code, *old, middle), Decimal("1.26"))
        self.assertEqual(item_score(code, *old, middle, recent), Decimal("1.344"))

    def test_rural_and_zone_share_1_7_points(self):
        rural = record("daegu_rural", "grade_ra", date(2010, 3, 1), date(2015, 2, 28))
        zone = record("daegu_special_zone", "grade_ra", date(2016, 3, 1), date(2021, 2, 28))
        self.assertEqual(item_score(rural.item_code, rural), Decimal("1.46"))
        summary = score_summary_from_records({rural.item_code: [rural], zone.item_code: [zone]}, region_code="daegu")
        self.assertEqual((summary["items"]["daegu_special_zone"], summary["total"]), (Decimal("0.24"), Decimal("1.7")))

    def test_research_and_practice_schools(self):
        code = "daegu_designated_school"
        self.assertEqual(item_score(code, record(code, "practice_partner", date(2020, 3, 1), date(2022, 2, 28))), Decimal("0.08"))
        halves = [record(code, "practice_partner", date(2020, 3, 1), date(2020, 6, 30)), record(code, "practice_partner", date(2020, 9, 1), date(2020, 12, 31))]
        self.assertEqual(item_score(code, *halves), Decimal("0.04"))
        old = record(code, "research", date(2000, 3, 1), date(2012, 2, 29))
        self.assertEqual(item_score(code, old), Decimal("0.84"))
        self.assertEqual(item_score(code, old, record(code, "research", date(2012, 3, 1), date(2013, 2, 28))), Decimal("0.924"))
        local = record(code, "research", date(2012, 3, 1), date(2027, 2, 28))
        common = record("common_research_school", "", date(2005, 3, 1), date(2010, 2, 28))
        summary = score_summary_from_records({common.item_code: [common], code: [local]}, region_code="daegu")
        self.assertEqual((summary["items"][code], summary["total"]), (Decimal("0.7"), Decimal("1.7")))

    def test_dispatch_limit_before_march_2012(self):
        code = "daegu_dispatch"
        old = record(code, "dispatch", date(2005, 3, 1), date(2012, 2, 29))
        self.assertEqual(item_score(code, old), Decimal("0.5"))
        self.assertEqual(item_score(code, old, record(code, "itinerant", date(2012, 3, 1), date(2013, 2, 28))), Decimal("0.54"))

    def test_special_career_limits(self):
        code = "daegu_special_career"
        def period(variant, start, end):
            return record(code, variant, start, end)
        improvement = period("school_improvement", date(2015, 3, 1), date(2017, 2, 28))
        self.assertEqual(item_score(code, improvement), Decimal("0.144"))
        self.assertEqual(item_score(code, period("long_service", date(2000, 3, 1), date(2007, 2, 28))), Decimal("0.3"))
        full = [period(variant, date(2012, 3, 1), date(2027, 2, 28)) for variant in ("welfare_school", "school_improvement", "grade_6_homeroom", "future_school")]
        awards = [record("daegu_activity_award", year=str(year)) for year in (2020, 2020, 2021)]
        self.assertEqual(item_score(code, *full), Decimal("1.55"))
        self.assertEqual(item_score("daegu_activity_award", *awards), Decimal("0.048"))
        summary = score_summary_from_records({code: full, "daegu_activity_award": awards}, region_code="daegu")
        self.assertEqual((summary["items"]["daegu_activity_award"], summary["total"]), (Decimal("0"), Decimal("1.55")))

    def test_best_certificate_only(self):
        code = "daegu_certificate"
        records = [record(code, "level_3"), record(code, "level_1")]
        self.assertEqual(item_score(code, *records), Decimal("0.5"))
        self.assertEqual([bool(text) for text in notices(code, *records)], [True, False])

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("daegu_island_remote", {"variant": "grade_ga", "start_date": "1998-03-01", "end_date": "1999-02-28"}),
            ("daegu_rural", {"variant": "until_2008", "start_date": "2009-03-01", "end_date": "2010-02-28"}),
            ("daegu_special_education", {"variant": "special_school", "start_date": "2004-03-02", "end_date": "2005-02-28"}),
            ("daegu_special_career", {"variant": "rural_whole_school", "start_date": "2019-03-01", "end_date": "2020-02-29"}),
            ("daegu_activity_award", {"year": "2013"}),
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


class DaeguScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="daegu-user")
        Profile.objects.create(user=self.user, primary_region="daegu", area="daegu")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("daegu").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 9.99<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2027 승진후보자 명부 작성 요령(초등)")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="daegu")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "daegu", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.daegu.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.daegu.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
