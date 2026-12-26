"""Daejeon 2027 rules, checked against the 2026학년도 유·초등 평정 편람."""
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
    "daejeon_island_remote": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "grade_ga"},
    "daejeon_hansen": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "daejeon_special_education": {"institution": "예시학교", "start_date": "2003-03-01", "end_date": "2003-03-31", "variant": "special_school"},
    "daejeon_leadership": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "head_teacher"},
    "daejeon_education_specialist": {"institution": "교육청", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "daejeon_it_certificate": {"label": "컴퓨터활용능력 1급", "event_date": "2010-06-01", "variant": "level_1"},
    "daejeon_rural": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "daejeon_lesson_contest": {"label": "수업연구대회", "event_date": "2003-06-01", "variant": "grade_1"},
    "daejeon_designated_research": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "superintendent"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "daejeon_island_remote": "0.042", "daejeon_hansen": "0.021", "daejeon_special_education": "0.021",
    "daejeon_leadership": "0.021", "daejeon_education_specialist": "0.0075", "daejeon_it_certificate": "0.75",
    "daejeon_rural": "0.01", "daejeon_lesson_contest": "0.1", "daejeon_designated_research": "0.01",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="daejeon")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="daejeon")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("daejeon").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class DaejeonCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("daejeon")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("daejeon", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("daejeon")
        self.assertEqual(rules.CATEGORY_BY_CODE["common_bonus"]["max_score"], Decimal("3.5"))
        self.assertEqual(rules.CATEGORY_BY_CODE["regional_bonus"]["max_score"], Decimal("9.616"))
        for code in ("common_bonus", "regional_bonus", "training", "work", "career"):
            category = rules.CATEGORY_BY_CODE[code]
            self.assertEqual(sum(item["max_score"] for item in category["items"]), category["max_score"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = {
            "daejeon_island_remote": [("grade_ga", 2010), ("grade_na", 2010), ("grade_da", 2010), ("grade_ra", 2010)],
            "daejeon_special_education": [("special_school", 2003), ("special_class", 1990), (None, None), ("special_class", 2003)],
            "daejeon_leadership": [("head_teacher", 2010), ("neulbom_head", 2026)],
            "daejeon_education_specialist": [("", 2024), ("", 2026)],
            "daejeon_designated_research": [
                ("superintendent", 2010), ("attached_school", 2004), ("attached_school", 2010), ("marine_center", 2010),
                ("institute", 2010), ("early_childhood", 2015), ("career_center", 2026), ("special_center", 2016),
            ],
        }
        for code, variants in cases.items():
            rows = get_ruleset("daejeon").ITEM_BY_CODE[code]["rate_guide"]["tables"][0]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                if variant is None:
                    continue
                with self.subTest(code=code, row=row[0]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="daejeon"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="daejeon"), Decimal(row[-1]))


class DaejeonCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="daejeon")
        self.assertEqual({code: summary["items"][code] for code in EXPECTED},
                         {code: Decimal(value) for code, value in EXPECTED.items()})
        self.assertEqual(summary["total"], sum(Decimal(value) for value in EXPECTED.values()))

    def test_career_example_printed_in_the_manual(self):
        # 가경력 13년 3월 10일, 나경력 1년 8월 20일, 초과 나경력 5년 = 68.531
        records = [
            record("career_history", "base_ga", date(2013, 11, 19), date(2027, 2, 28)),
            record("career_history", "base_na", date(2012, 3, 1), date(2013, 11, 20)),
            record("career_history", "excess_na", date(2007, 3, 1), date(2012, 2, 29)),
        ]
        self.assertEqual(item_score("career_history", *records), Decimal("68.531"))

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
        for value, expected in [("95.01", "6"), ("95", "5.7"), ("90", "5.4"), ("85", "5.1"), ("60", "5.1"), ("59", "0")]:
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

    def test_island_remote_limits_before_and_after_1998(self):
        code = "daejeon_island_remote"
        old = record(code, "grade_ga", date(1990, 1, 1), date(1997, 12, 31))
        new = record(code, "grade_ga", date(1998, 1, 1), date(2001, 12, 31))
        across = record(code, "grade_ga", date(1996, 1, 1), date(1999, 12, 31))
        self.assertEqual(item_score(code, old), Decimal("2"))
        self.assertEqual(item_score(code, new), Decimal("0.612"))
        self.assertEqual(item_score(code, across), Decimal("1.62"))
        self.assertEqual(item_score(code, old, new), Decimal("2"))

    def test_special_education_rates_limits_and_end(self):
        code = "daejeon_special_education"
        early = record(code, "special_class", date(1994, 3, 1), date(1996, 2, 29))
        self.assertEqual(item_score(code, early), Decimal("0.378"))
        late = record(code, "special_class", date(1994, 9, 22), date(1995, 9, 21))
        self.assertEqual(item_score(code, late), Decimal("0.126"))
        after_1998 = record(code, "special_school", date(1998, 1, 1), date(2005, 12, 31))
        self.assertEqual(item_score(code, after_1998), Decimal("0.625"))
        self.assertIn("2004.2.29.", notices(code, after_1998)[0])
        before_1998 = record(code, "special_school", date(1990, 1, 1), date(1997, 12, 31))
        self.assertEqual(item_score(code, before_1998), Decimal("1.25"))

    def test_leadership_five_years_before_1998_and_shared_limit(self):
        code = "daejeon_leadership"
        old = record(code, "head_teacher", date(1990, 1, 1), date(1997, 12, 31))
        new = record(code, "head_teacher", date(1998, 1, 1), date(1998, 12, 31))
        long = record(code, "head_teacher", date(2010, 3, 1), date(2025, 2, 28))
        neulbom = record(code, "neulbom_head", date(2024, 3, 1), date(2027, 2, 28))
        self.assertEqual(item_score(code, old), Decimal("1.26"))
        self.assertEqual(item_score(code, old, new), Decimal("1.512"))
        self.assertEqual(item_score(code, neulbom), Decimal("0.504"))
        self.assertEqual(item_score(code, long, neulbom), Decimal("1.75"))

    def test_specialist_rate_changes_in_march_2025(self):
        code = "daejeon_education_specialist"
        self.assertEqual(item_score(code, record(code, "", date(2024, 3, 1), date(2026, 2, 28))), Decimal("0.342"))
        self.assertEqual(item_score(code, record(code, "", date(2020, 3, 1), date(2025, 2, 28))), Decimal("0.756"))

    def test_certificate_rural_and_contest_limits(self):
        code = "daejeon_it_certificate"
        self.assertEqual(item_score(code, record(code, "level_2", event=date(2010, 1, 1)), record(code, "level_2", event=date(2011, 1, 1))), Decimal("0.75"))
        code = "daejeon_rural"
        self.assertEqual(item_score(code, record(code, "", date(2001, 1, 1), date(2002, 12, 31))), Decimal("0.12"))
        self.assertEqual(item_score(code, record(code, "", date(2010, 1, 1), date(2015, 12, 31))), Decimal("0.36"))
        code = "daejeon_lesson_contest"
        self.assertEqual(item_score(code, *[record(code, "grade_1", event=date(2003, 1, 1)) for _ in range(6)]), Decimal("0.5"))
        self.assertEqual(item_score(code, record(code, "grade_1", event=date(2004, 3, 1))), Decimal("0"))
        self.assertFalse(form_for(code, event_date="2004-03-01").is_valid())

    def test_research_schools_share_one_point(self):
        common = record("common_research_school", "", date(2022, 3, 1), date(2026, 2, 28))
        local = record("daejeon_designated_research", "superintendent", date(2010, 3, 1), date(2015, 2, 28))
        summary = score_summary_from_records({common.item_code: [common], local.item_code: [local]}, region_code="daejeon")
        self.assertEqual(summary["items"]["common_research_school"], Decimal("0.864"))
        self.assertEqual(summary["items"]["daejeon_designated_research"], Decimal("0.136"))
        self.assertEqual(summary["total"], Decimal("1"))

    def test_special_center_is_limited_to_five_years(self):
        code = "daejeon_designated_research"
        center = record(code, "special_center", date(2015, 3, 1), date(2022, 2, 28))
        self.assertEqual(item_score(code, center), Decimal("0.6"))

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("daejeon_special_education", {"start_date": "2004-03-01", "end_date": "2005-02-28"}),
            ("daejeon_leadership", {"variant": "neulbom_head", "start_date": "2024-03-01", "end_date": "2025-02-28"}),
            ("daejeon_designated_research", {"variant": "career_center", "start_date": "2025-03-01", "end_date": "2026-02-28"}),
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


class DaejeonScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="daejeon-user")
        Profile.objects.create(user=self.user, primary_region="daejeon", area="daejeon")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("daejeon").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 9.616<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2026학년도 유·초등 평정 편람")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="daejeon")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "daejeon", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.daejeon.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.daejeon.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
