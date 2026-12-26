"""Seoul 2027 rules, checked against the 2026 교육공무원 인사실무 매뉴얼."""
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
    "seoul_leadership": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "seoul_specialist": {"institution": "예시기관", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "seoul_island_remote": {"institution": "예시학교", "start_date": "1996-03-01", "end_date": "1996-03-31", "variant": "grade_ga"},
    "seoul_designated_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "research"},
    "seoul_special_education": {"institution": "예시학교", "start_date": "2005-03-01", "end_date": "2005-03-31", "variant": "special_school"},
    "seoul_neulbom": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "seoul_youth_recent": {"institution": "예시학교", "start_date": "2021-03-01", "end_date": "2021-03-31"},
    "seoul_youth_former": {"institution": "예시학교", "start_date": "2018-03-01", "end_date": "2018-03-31"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "seoul_leadership": "0.021", "seoul_specialist": "0.021", "seoul_island_remote": "0.042",
    "seoul_designated_school": "0.01", "seoul_special_education": "0.021", "seoul_neulbom": "0.005",
    "seoul_youth_recent": "0.006", "seoul_youth_former": "0.006",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="seoul")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="seoul")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("seoul").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class SeoulCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("seoul")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("seoul", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("seoul")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("7.48")})
        # 보직 2.48 + 장학사 1.0 + 도서·벽지 2.0 + 4번 항목 1.25 + 청소년단체 0.75
        items = rules.ITEM_BY_CODE
        self.assertEqual(sum(items[code]["max_score"] for code in (
            "seoul_leadership", "seoul_specialist", "seoul_island_remote", "seoul_designated_school", "seoul_youth_former",
        )), limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("seoul_island_remote", [("grade_ga", 1997), ("grade_na", 1985), ("grade_da", 1990), ("grade_ra", 1997), ("hansen", 1997)]),
            ("seoul_designated_school", [("research", 2026), ("good_school", 2007), ("afterschool", 2007), ("training_partner", 2007),
                                         ("teacher_evaluation", 2010), ("improvement", 2020), ("practice", 2003), ("practice", 2004)]),
            ("seoul_youth_former", [("", 2013), ("", 2014)]),
        ]
        for code, variants in cases:
            rows = get_ruleset("seoul").ITEM_BY_CODE[code]["rate_guide"]["tables"][0]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="seoul"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="seoul"), Decimal(row[-1]))


class SeoulCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="seoul")
        self.assertEqual({code: summary["items"][code] for code in EXPECTED},
                         {code: Decimal(value) for code, value in EXPECTED.items()})
        self.assertEqual(summary["total"], sum(Decimal(value) for value in EXPECTED.values()))

    def test_career_examples_printed_in_the_manual(self):
        # 매뉴얼 403쪽: 가 14년 + 나 1년 + 초과 가 5년 = 69.724
        code = "career_history"
        self.assertEqual(item_score(
            code,
            record(code, "base_ga", date(2015, 3, 1), date(2027, 2, 28)),
            record(code, "base_ga", date(2007, 3, 1), date(2009, 2, 28)),
            record(code, "base_na", date(2009, 3, 1), date(2010, 2, 28)),
            record(code, "excess_ga", date(2002, 3, 1), date(2007, 2, 28)),
        ), Decimal("69.724"))
        # 매뉴얼 403쪽: 가 12년 + 나 3년, 초과 가 2년 + 나 3년 = 68.590
        self.assertEqual(item_score(
            code,
            record(code, "base_ga", date(2015, 3, 1), date(2027, 2, 28)),
            record(code, "base_na", date(2012, 3, 1), date(2015, 2, 28)),
            record(code, "excess_ga", date(2010, 3, 1), date(2012, 2, 29)),
            record(code, "excess_na", date(2007, 3, 1), date(2010, 2, 28)),
        ), Decimal("68.590"))

    def test_work_example_printed_in_the_manual(self):
        # 412쪽 사례 1의 계산: 95점, 90점, 87.5점을 34/33/33으로 반영하면 90.875
        code = "work_performance"
        records = [record(code, year=str(year), value=value) for year, value in
                   [(2026, "95"), (2025, "90"), (2024, "87.5")]]
        self.assertEqual(item_score(code, *records), Decimal("90.875"))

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
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="seoul")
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

    def test_leadership_basic_points_and_former_limit(self):
        code = "seoul_leadership"
        def period(start, end):
            return record(code, "", start, end)
        former = period(date(1999, 3, 1), date(2009, 2, 28))
        self.assertEqual(item_score(code, former), Decimal("1.75"))
        self.assertEqual(item_score(code, former, period(date(2009, 3, 1), date(2010, 2, 28))), Decimal("2"))
        # 2점을 채워도 2022.2.28.까지의 초과 기간은 반영하지 않음
        self.assertEqual(item_score(code, former, period(date(2009, 3, 1), date(2022, 2, 28))), Decimal("2"))

    def test_leadership_excess_starts_after_two_points(self):
        code = "seoul_leadership"
        def period(start, end):
            return record(code, "", start, end)
        first = period(date(2012, 3, 1), date(2022, 2, 28))
        self.assertEqual(item_score(code, first, period(date(2022, 3, 1), date(2024, 2, 29))), Decimal("2.24"))
        self.assertEqual(item_score(code, first, period(date(2022, 3, 1), date(2027, 2, 28))), Decimal("2.48"))
        # 7년 1.764점 + 2022.3.1. 이후 11개월 7.14일로 2점을 채우고 남은 12개월 22일이 초과 경력
        seven, two = period(date(2015, 3, 1), date(2022, 2, 28)), period(date(2023, 3, 1), date(2025, 2, 28))
        for records in [(seven, two), (two, seven)]:
            self.assertEqual(item_score(code, *records), Decimal("2.12726"))
        # 2점을 꼭 채우지 못하면 초과 경력이 없음
        self.assertEqual(item_score(code, seven, period(date(2023, 3, 1), date(2024, 1, 31))), Decimal("1.995"))

    def test_island_remote_dates_and_limits(self):
        code = "seoul_island_remote"
        across = record(code, "grade_ga", date(1997, 3, 1), date(1999, 2, 28))
        self.assertEqual(item_score(code, across), Decimal("0.42"))
        self.assertIn("1997.12.31.", notices(code, across)[0])
        hansen = record(code, "hansen", date(1988, 1, 1), date(1994, 12, 31))
        self.assertEqual(item_score(code, hansen), Decimal("1.25"))
        self.assertEqual(item_score(code, hansen, record(code, "grade_ga", date(1995, 1, 1), date(1997, 12, 31))), Decimal("2"))

    def test_practice_teaching_rate_change(self):
        across = record("seoul_designated_school", "practice", date(2003, 3, 1), date(2005, 2, 28))
        self.assertEqual(item_score(across.item_code, across), Decimal("0.372"))

    def test_special_class_rate_depends_on_when_it_started(self):
        code = "seoul_special_education"
        early = record(code, "special_class", date(1994, 3, 1), date(1996, 2, 29))
        self.assertEqual(item_score(code, early), Decimal("0.378"))
        late = record(code, "special_class", date(1994, 10, 1), date(1996, 2, 29))
        self.assertEqual(item_score(code, late), Decimal("0.1785"))
        self.assertEqual(item_score(code, record(code, "special_school", date(2005, 3, 1), date(2007, 2, 28))), Decimal("0.21"))
        returnee = record(code, "returnee_class", date(2009, 3, 1), date(2011, 2, 28))
        self.assertEqual(item_score(code, returnee), Decimal("0.126"))
        self.assertIn("2010.2.28.", notices(code, returnee)[0])

    def test_youth_groups_before_and_after_2019(self):
        former, recent = (record(code, "", date(2013, 3, 1), date(2027, 2, 28)) for code in ("seoul_youth_former", "seoul_youth_recent"))
        self.assertEqual(item_score("seoul_youth_former", former), Decimal("0.408"))
        self.assertEqual(item_score("seoul_youth_recent", recent), Decimal("0.228"))
        self.assertEqual(item_score("seoul_youth_former", record("seoul_youth_former", "", date(2005, 3, 1), date(2018, 12, 31))), Decimal("0.75"))

    def test_designated_items_share_1_25_with_the_common_research_school(self):
        common = record("common_research_school", "", date(2022, 3, 1), date(2026, 2, 28))
        school = record("seoul_designated_school", "research", date(2010, 3, 1), date(2012, 2, 29))
        special = record("seoul_special_education", "special_school", date(2004, 1, 1), date(2005, 12, 31))
        youth = record("seoul_youth_recent", "", date(2019, 3, 1), date(2020, 2, 29))
        summary = score_summary_from_records({entry.item_code: [entry] for entry in (common, school, special, youth)}, region_code="seoul")
        self.assertEqual([summary["items"][entry.item_code] for entry in (common, school, special, youth)],
                         [Decimal("0.864"), Decimal("0.24"), Decimal("0.146"), Decimal("0")])
        self.assertEqual(summary["total"], Decimal("1.25"))

    def test_highest_regional_total_is_7_48(self):
        full = (date(1980, 3, 1), date(2027, 2, 28))
        variants = {"seoul_island_remote": "grade_ga", "seoul_designated_school": "research", "seoul_special_education": "special_school"}
        records = {code: [record(code, variants.get(code, ""), *full)] for code in EXAMPLES if code.startswith("seoul_")}
        self.assertEqual(score_summary_from_records(records, region_code="seoul")["total"], Decimal("7.48"))

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("seoul_island_remote", {"start_date": "1998-01-01", "end_date": "1999-02-28"}),
            ("seoul_designated_school", {"variant": "good_school", "start_date": "2005-03-01", "end_date": "2006-06-30"}),
            ("seoul_special_education", {"start_date": "2006-01-01", "end_date": "2006-12-31"}),
            ("seoul_neulbom", {"start_date": "2024-03-01", "end_date": "2025-02-28"}),
            ("seoul_youth_recent", {"start_date": "2022-03-01", "end_date": "2023-02-28"}),
            ("seoul_youth_former", {"start_date": "2019-01-01", "end_date": "2019-12-31"}),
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


class SeoulScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="seoul-user")
        Profile.objects.create(user=self.user, primary_region="seoul", area="seoul")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("seoul").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 7.48<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2026 교육공무원 인사실무 매뉴얼")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="seoul")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "seoul", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.seoul.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.seoul.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
