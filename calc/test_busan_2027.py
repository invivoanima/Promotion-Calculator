"""Busan 2027 rules, checked against the 2026학년도 교육공무원 승진규정에 따른 사무처리 요령(유·초등)."""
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
    "busan_island_remote": {"institution": "예시분교", "start_date": "2010-03-01", "end_date": "2010-03-31", "variant": "grade_ra"},
    "busan_rural": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "improvement"},
    "busan_head": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "head"},
    "busan_specialist": {"institution": "예시교육지원청", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "busan_special_education": {"institution": "예시학교", "start_date": "2003-03-01", "end_date": "2003-03-31", "variant": "special_class"},
    "busan_certificate": {"label": "컴퓨터활용능력 1급", "event_date": "2010-05-01", "variant": "high"},
    "busan_designated_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "research"},
    "busan_teaching_practice": {"institution": "예시학교", "year": "2026", "value": "4"},
    "busan_excellent_teacher": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31"},
    "busan_roster_teacher": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "first_year"},
    "busan_balanced_school": {"institution": "예시학교", "start_date": "2026-03-01", "end_date": "2026-03-31", "variant": "west_north"},
}
EXPECTED = {
    "career_history": "4.266", "work_performance": "30.6", "training_qualification": "8.75",
    "training_job": "5.7", "training_research": "1.5", "common_research_school": "0.018",
    "common_foreign_institution": "0.015", "common_training_credit": "0.08", "common_school_violence": "0.1",
    "busan_island_remote": "0.017", "busan_rural": "0.01", "busan_head": "0.021", "busan_specialist": "0.021",
    "busan_special_education": "0.0105", "busan_certificate": "0.5", "busan_designated_school": "0.01",
    "busan_teaching_practice": "0.08", "busan_excellent_teacher": "0.007", "busan_roster_teacher": "0.014",
    "busan_balanced_school": "0.0033",
}


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data} if variant else data)


def item_score(code, *records):
    return calculate_item_score_from_records(code, records, region_code="busan")


def notices(code, *records):
    return [entry.rule_notice for entry in mark_selected_records(list(records), code, region_code="busan")]


def form_for(code, **overrides):
    return ScoreRecordInputForm(get_ruleset("busan").ITEM_BY_CODE[code], data={**EXAMPLES[code], **overrides})


class BusanCatalogTests(SimpleTestCase):
    def test_provider_is_independent_and_complete(self):
        rules = get_ruleset("busan")
        self.assertEqual((rules.RULE_YEAR, rules.REGIONAL_BONUS_AVAILABLE, rules.RULE_NOTICE), (2027, True, ""))
        self.assertEqual(set(rules.ITEM_BY_CODE), set(EXAMPLES))
        self.assertEqual([category["code"] for category in rules.CATEGORIES],
                         [category["code"] for category in get_ruleset("jeonnam").CATEGORIES])
        for file in Path(rules.__file__).parent.glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    self.assertNotIn("scoring.regions", node.module)
        self.assertEqual(get_ruleset("busan", 2026).RULE_YEAR, 2026)

    def test_limits_match_the_printed_totals(self):
        rules = get_ruleset("busan")
        limits = {code: category["max_score"] for code, category in rules.CATEGORY_BY_CODE.items()}
        self.assertEqual(limits, {"career": 70, "work": 100, "training": 30, "common_bonus": Decimal("3.5"), "regional_bonus": Decimal("10")})
        # 선택가산점 총합 상한은 10점이며 항목 상한의 합은 그보다 큼
        items = rules.ITEM_BY_CODE
        self.assertEqual(Decimal("10"), limits["regional_bonus"])

    def test_printed_rates_equal_calculated_rates(self):
        """Every period rate shown on screen is what one month and one day score."""
        cases = [
            ("busan_island_remote", 0, [("grade_ga", 1990), ("grade_na", 1990), ("grade_da", 1990), ("grade_ra", 1990), ("grade_ga", 1999), ("grade_na", 1999), ("grade_da", 1999), ("grade_ra", 1999), ("grade_ga", 2002), ("grade_na", 2002), ("grade_da", 2002), ("grade_ra", 2002), ("grade_ga", 2010), ("grade_na", 2010), ("grade_da", 2010), ("grade_ra", 2010)]),
            ("busan_rural", 0, [("gijang", 1997), ("gijang", 2010), ("gangseo", 2002), ("gangseo", 2010), ("cheonga_before_2015", 2016), ("cheonga_since_2015", 2015), ("cheonga_since_2015", 2016), ("raised_rate", 2020), ("improvement", 2007)]),
            ("busan_head", 0, [("head", 2020), ("dispatch", 2002), ("itinerant", 2016)]),
            ("busan_special_education", 0, [("special_school", 2004), ("special_class_before_1995", 1990), ("special_class", 1995), ("integrated_class", 2002), ("hansen_school", 2005)]),
            ("busan_designated_school", 0, [("research", 2020), ("invention", 2002), ("invention", 2009), ("gifted", 2015), ("training_partner", 2015), ("english_center", 2015), ("new_school", 2023), ("youth", 2023), ("korean_class", 2016), ("safety_school", 2024), ("alternative_school", 2025)]),
            ("busan_excellent_teacher", 0, [("", 2014), ("", 2016)]),
            ("busan_roster_teacher", 0, [("first_year", 2018), ("second_year", 2019)]),
            ("busan_balanced_school", 0, [("west_north", 2024), ("south", 2024)]),
        ]
        for code, table, variants in cases:
            rows = get_ruleset("busan").ITEM_BY_CODE[code]["rate_guide"]["tables"][table]["rows"]
            self.assertEqual(len(rows), len(variants))
            for row, (variant, year) in zip(rows, variants):
                with self.subTest(code=code, row=row[:2]):
                    month = record(code, variant, date(year, 5, 1), date(year, 5, 31))
                    day = record(code, variant, date(year, 5, 1), date(year, 5, 1))
                    self.assertEqual(calculate_record_score(month, region_code="busan"), Decimal(row[-2]))
                    self.assertEqual(calculate_record_score(day, region_code="busan"), Decimal(row[-1]))


class BusanCalculationTests(SimpleTestCase):
    def test_every_example_and_total(self):
        records = {}
        for code in EXAMPLES:
            form = form_for(code)
            self.assertTrue(form.is_valid(), (code, form.errors))
            records[code] = [form.apply_to_record(ScoreRecord(item_code=code))]
        summary = score_summary_from_records(records, region_code="busan")
        self.assertEqual({code: summary["items"][code] for code in EXPECTED},
                         {code: Decimal(value) for code, value in EXPECTED.items()})
        self.assertEqual(summary["total"], sum(Decimal(value) for value in EXPECTED.values()))

    def test_thirty_days_short_of_a_month_count_as_29(self):
        # 요령 4쪽이 따르는 공무원보수 등의 업무지침.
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
        summary = score_summary_from_records({qualification.item_code: [qualification]}, region_code="busan")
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

    def test_training_credit_allows_more_to_february_2004(self):
        code = "common_training_credit"
        self.assertEqual(item_score(code, record(code, year="2003", value="8")), Decimal("0.12"))
        self.assertEqual(item_score(code, record(code, year="2004", value="8")), Decimal("0.08"))

    def test_island_points_earned_by_february_2004_are_kept(self):
        code = "busan_island_remote"
        old = record(code, "grade_ga", date(1993, 3, 1), date(1996, 2, 29))
        recent = record(code, "grade_ga", date(2005, 3, 1), date(2008, 2, 29))
        self.assertEqual(item_score(code, old), Decimal("2"))
        self.assertEqual(item_score(code, old, recent), Decimal("2"))
        self.assertEqual(item_score(code, recent), Decimal("1"))
        middle = record(code, "grade_ra", date(1998, 1, 1), date(1999, 12, 31))
        self.assertEqual(item_score(code, middle, recent), Decimal("1"))

    def location_summary(self, *records):
        grouped = {}
        for entry in records:
            grouped.setdefault(entry.item_code, []).append(entry)
        return score_summary_from_records(grouped, region_code="busan")["items"]

    def test_location_limits_follow_table_5(self):
        island, rural, award, special = "busan_island_remote", "busan_rural", "busan_excellent_teacher", "busan_special_education"
        early_island = record(island, "grade_ga", date(1990, 3, 1), date(1994, 2, 28))
        early_rural = record(rural, "gijang", date(1996, 3, 1), date(2004, 2, 29))
        early_special = record(special, "special_school", date(1980, 3, 1), date(1990, 2, 28))
        late_award = record(award, "", date(2016, 3, 1), date(2022, 2, 28))
        result = self.location_summary(early_island, early_rural, early_special, late_award)
        self.assertEqual([result[code] for code in (island, rural, special, award)], [Decimal("2"), Decimal("1.44"), Decimal("1.25"), Decimal("0")])
        # 2004.3.1.~2011.2.28.은 도서·벽지와 농어촌을 따로 채우고, 그 뒤에는 합하여 1점
        island_2005 = record(island, "grade_ga", date(2005, 3, 1), date(2008, 2, 29))
        rural_2008 = record(rural, "improvement", date(2008, 3, 1), date(2011, 2, 28))
        rural_2011 = record(rural, "improvement", date(2011, 3, 1), date(2013, 2, 28))
        result = self.location_summary(island_2005, rural_2008, rural_2011)
        self.assertEqual((result[island], result[rural]), (Decimal("1"), Decimal("0.36")))
        result = self.location_summary(record(island, "grade_na", date(2005, 3, 1), date(2007, 8, 31)), rural_2011)
        self.assertEqual((result[island], result[rural]), (Decimal("0.81"), Decimal("0.19")))

    def test_location_limits_since_2016(self):
        island, rural, award, special = "busan_island_remote", "busan_rural", "busan_excellent_teacher", "busan_special_education"
        recent_rural = record(rural, "cheonga_since_2015", date(2016, 3, 1), date(2019, 2, 28))
        recent_award = record(award, "", date(2019, 3, 1), date(2024, 2, 29))
        result = self.location_summary(recent_rural, recent_award)
        self.assertEqual((result[rural], result[award]), (Decimal("0.612"), Decimal("0.138")))
        short_special = record(special, "special_school", date(2003, 3, 1), date(2004, 2, 29))
        result = self.location_summary(recent_rural, recent_award, short_special)
        self.assertEqual((result[special], result[rural], result[award]), (Decimal("0.252"), Decimal("0.612"), Decimal("0.136")))
        short_island = record(island, "grade_ra", date(2010, 3, 1), date(2011, 2, 28))
        result = self.location_summary(recent_rural, recent_award, short_island)
        self.assertEqual((result[island], result[rural], result[award]), (Decimal("0.204"), Decimal("0.612"), Decimal("0.138")))

    def test_head_limits(self):
        code = "busan_head"
        old = record(code, "head", date(1990, 1, 1), date(1997, 12, 31))
        self.assertEqual(item_score(code, old), Decimal("1.25"))
        self.assertEqual(item_score(code, old, record(code, "dispatch", date(2002, 1, 1), date(2002, 12, 31))), Decimal("1.502"))
        self.assertEqual(item_score(code, record(code, "itinerant", date(2016, 3, 1), date(2027, 2, 28))), Decimal("0.75"))
        self.assertEqual(item_score(code, record(code, "head", date(2010, 3, 1), date(2027, 2, 28))), Decimal("1.75"))

    def test_teaching_practice_year_and_total_limits(self):
        code = "busan_teaching_practice"
        def weeks(year, value):
            return record(code, year=str(year), value=str(value))
        self.assertEqual(item_score(code, weeks(2020, 4), weeks(2020, 4)), Decimal("0.12"))
        former = [weeks(year, 6) for year in range(2015, 2024)]
        self.assertEqual(item_score(code, *former), Decimal("0.25"))
        self.assertEqual(item_score(code, *former, weeks(2024, 6)), Decimal("0.37"))
        self.assertEqual(item_score(code, *former, weeks(2024, 6), weeks(2025, 6), weeks(2026, 6)), Decimal("0.5"))

    def test_research_schools_share_limits(self):
        code = "busan_designated_school"
        old = record(code, "research", date(1995, 3, 1), date(2009, 2, 28))
        recent = record(code, "research", date(2009, 3, 1), date(2010, 2, 28))
        self.assertEqual(item_score(code, old), Decimal("1.25"))
        self.assertEqual(item_score(code, old, recent), Decimal("1.37"))
        gifted = [record(code, variant, date(2012, 3, 1), date(2015, 2, 28)) for variant in ("gifted", "training_partner")]
        self.assertEqual(item_score(code, *gifted), Decimal("0.5"))
        common = record("common_research_school", "", date(2010, 3, 1), date(2015, 2, 28))
        practice = [record("busan_teaching_practice", year=str(year), value="6") for year in (2025, 2026)]
        summary = score_summary_from_records({
            "common_research_school": [common], code: [record(code, "research", date(2015, 3, 1), date(2018, 2, 28))],
            "busan_teaching_practice": practice,
        }, region_code="busan")
        self.assertEqual((summary["items"][code], summary["items"]["busan_teaching_practice"], summary["total"]), (Decimal("0.36"), Decimal("0.14"), Decimal("1.5")))

    def test_roster_and_specialist_limits(self):
        code = "busan_roster_teacher"
        self.assertEqual(item_score(code, record(code, "first_year", date(2024, 9, 1), date(2025, 8, 31)),
                                    record(code, "second_year", date(2025, 9, 1), date(2026, 8, 31))), Decimal("0.5"))
        self.assertEqual(item_score("busan_specialist", record("busan_specialist", "", date(2010, 3, 1), date(2027, 2, 28))), Decimal("0.75"))

    def test_best_certificate_only(self):
        code = "busan_certificate"
        records = [record(code, "low"), record(code, "high")]
        self.assertEqual(item_score(code, *records), Decimal("0.5"))
        self.assertEqual([bool(text) for text in notices(code, *records)], [True, False])

    def test_periods_wholly_outside_the_recognized_dates_are_rejected(self):
        for code, overrides in [
            ("busan_island_remote", {"variant": "grade_ga", "start_date": "2015-03-01", "end_date": "2016-02-29"}),
            ("busan_special_education", {"variant": "hansen_school", "start_date": "2006-03-01", "end_date": "2007-02-28"}),
            ("busan_designated_school", {"variant": "youth", "start_date": "2024-03-01", "end_date": "2025-02-28"}),
            ("busan_balanced_school", {"variant": "south", "start_date": "2020-03-01", "end_date": "2021-02-28"}),
            ("busan_teaching_practice", {"year": "2003"}), ("busan_teaching_practice", {"value": "0"}),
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


class BusanScreenTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="busan-user")
        Profile.objects.create(user=self.user, primary_region="busan", area="busan")

    def test_member_can_open_save_edit_delete_every_item(self):
        self.client.force_login(self.user)
        for code, data in EXAMPLES.items():
            with self.subTest(code=code):
                url = reverse("calc:score_item", args=[code])
                response = self.client.get(url)
                item = get_ruleset("busan").ITEM_BY_CODE[code]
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
        self.assertContains(self.client.get(reverse("calc:dashboard")), "/ 10.0<")
        self.assertNotContains(self.client.get(reverse("calc:dashboard")), "교육청 원문 대조 전 기본 계산")
        self.assertContains(self.client.get(reverse("calc:resources")), "2026학년도 교육공무원 승진규정에 따른 사무처리 요령(유·초등)")

    def test_teacher_qualification_is_shared_and_old_regional_score_is_kept_but_unused(self):
        portfolio = RegionPortfolio.objects.create(user=self.user, region="busan")
        ScoreRecord.objects.create(user=self.user, portfolio=portfolio, item_code="training_qualification",
                                   category="training", scope="regional", label="교감", input_data={"value": "100"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], 0)
        ScoreRecord.objects.create(user=self.user, item_code="training_qualification", category="training",
                                   scope="national", label="1급 정교사", input_data={"value": "90"})
        self.assertEqual(score_summary(self.user, portfolio)["items"]["training_qualification"], Decimal("8.75"))
        self.assertEqual(ScoreRecord.objects.count(), 2)

    def test_guest_can_calculate_and_reads_2026_values_except_qualification(self):
        self.client.post(reverse("calc:region_select"), {"region": "busan", "action": "view"})
        storage = {}
        for code, data in EXAMPLES.items():
            url = reverse("calc:guest_score_item", args=[code])
            page = self.client.get(url)
            self.assertContains(page, 'data-guest-local-key="promotionCalculator.guestRecords.v1.busan.2027"')
            self.assertContains(page, 'data-guest-legacy-key="promotionCalculator.guestRecords.v1.busan.2026"')
            self.assertContains(page, 'data-guest-legacy-exclude="training_qualification"')
            storage = self.client.post(url, {**data, "action": "record_form", "guest_payload": json.dumps(storage)}).json()["storage"]
        response = self.client.post(reverse("calc:guest_score_index"), {"action": "hydrate", "guest_payload": json.dumps(storage)})
        self.assertEqual(response.context["summary"]["total"], sum(Decimal(value) for value in EXPECTED.values()))
        self.assertContains(response, 'data-guest-legacy-exclude="training_qualification"')
