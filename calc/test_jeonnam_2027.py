"""Jeonnam 2027 changes, checked against the printed pages of the 2027 manual."""
import json
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .forms import ScoreRecordInputForm
from .models import Profile, RegionPortfolio, ScoreRecord
from .scoring.registry import ACTIVE_RULE_YEARS, REGION_CODES, get_ruleset
from .services import calculate_item_score_from_records, calculate_record_score, mark_selected_records, score_summary_from_records


RURAL = "jeonnam_rural"
YEAR_2026 = (date(2026, 3, 1), date(2027, 2, 28))


def record(code, variant="", start=None, end=None, event=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end, event_date=event,
                       input_data={"variant": variant, **data})


def item_score(code, records):
    return calculate_item_score_from_records(code, records, region_code="jeonnam")


def notice(entry):
    return mark_selected_records([entry], entry.item_code, region_code="jeonnam")[0].rule_notice


class Jeonnam2027RulesTests(SimpleTestCase):
    def test_only_reviewed_regions_move_to_2027(self):
        self.assertEqual({code for code in REGION_CODES if ACTIVE_RULE_YEARS[code] == 2026},
                         {"incheon", "gwangju", "gyeonggi", "chungnam", "gyeongbuk", "gyeongnam"})
        rules = get_ruleset("jeonnam")
        self.assertEqual((rules.RULE_YEAR, rules.RULE_DATE, rules.ROSTER_DATE), (2027, "2027. 2. 28.", "2027. 3. 31."))
        self.assertEqual(get_ruleset("jeonnam", 2026).RULE_YEAR, 2026)

    def test_new_rural_and_city_rates_for_one_year_and_one_day(self):
        # Manual pages 11, 37 and 38.
        rates = {
            "rural_2026_1": ("0.0114", "0.00038"), "rural_2026_2": ("0.0105", "0.00035"),
            "rural_2026_3": ("0.0097", "0.00032"), "rural_2026_4": ("0.0079", "0.00026"),
            "rural_2026_5": ("0.0063", "0.00021"), "rural_2026_6": ("0.0053", "0.00018"),
            "city_2026_4": ("0.0079", "0.00026"), "city_2026_5": ("0.0063", "0.00021"),
            "city_2026_6": ("0.0053", "0.00018"),
        }
        for variant, (month, day) in rates.items():
            with self.subTest(variant=variant):
                self.assertEqual(item_score(RURAL, [record(RURAL, variant, *YEAR_2026)]), Decimal(month) * 12)
                one_day = record(RURAL, variant, date(2026, 3, 1), date(2026, 3, 1))
                self.assertEqual(item_score(RURAL, [one_day]), Decimal(day))

    def test_earlier_rural_rates_are_kept_and_split_at_2013(self):
        self.assertEqual(item_score(RURAL, [record(RURAL, "rural_old", date(2000, 3, 1), date(2002, 2, 28))]), Decimal("0.2856"))
        self.assertEqual(item_score(RURAL, [record(RURAL, "rural_3", date(2012, 3, 1), date(2014, 2, 28))]), Decimal("0.2148"))
        for variant, expected in [("rural_1", "0.144"), ("rural_2", "0.096"), ("rural_3", "0.072")]:
            with self.subTest(variant=variant):
                self.assertEqual(item_score(RURAL, [record(RURAL, variant, date(2025, 3, 1), date(2026, 2, 28))]), Decimal(expected))

    def test_grades_do_not_cross_the_2026_boundary(self):
        old = record(RURAL, "rural_1", date(2026, 2, 1), date(2026, 3, 31))
        new = record(RURAL, "rural_2026_1", date(2026, 2, 1), date(2026, 3, 31))
        self.assertEqual(item_score(RURAL, [old]), Decimal("0.012"))
        self.assertEqual(item_score(RURAL, [new]), Decimal("0.0114"))
        self.assertIn("새 급지", notice(old))
        self.assertEqual(notice(new), "")
        after = record(RURAL, "rural_2026_1", date(2027, 3, 1), date(2027, 3, 31))
        self.assertEqual(item_score(RURAL, [after]), Decimal("0"))

    def test_rural_limit_has_no_base_and_additional_split(self):
        eight_years = record(RURAL, "rural_1", date(2018, 3, 1), date(2026, 2, 28))
        self.assertEqual(calculate_record_score(eight_years, region_code="jeonnam"), Decimal("1.152"))
        self.assertEqual(item_score(RURAL, [eight_years]), Decimal("1"))
        mixed = [record(RURAL, "rural_1", date(2020, 3, 1), date(2026, 2, 28)), record(RURAL, "city_2026_4", *YEAR_2026)]
        self.assertEqual(item_score(RURAL, mixed), Decimal("0.9588"))
        mixed[0].start_date = date(2019, 3, 1)
        self.assertEqual(item_score(RURAL, mixed), Decimal("1"))

    def test_retired_additional_record_scores_zero_with_guidance(self):
        saved = record(RURAL, "rural_add", date(2024, 3, 1), date(2026, 2, 28))
        self.assertEqual(item_score(RURAL, [saved]), Decimal("0"))
        self.assertIn("근무 당시 급지", notice(saved))
        self.assertEqual(saved.input_data["variant"], "rural_add")

    def test_rural_form_requires_periods_to_match_the_grade(self):
        item = get_ruleset("jeonnam").ITEM_BY_CODE[RURAL]
        cases = [
            ("rural_1", "2025-03-01", "2026-02-28", True), ("rural_1", "2025-03-01", "2026-03-01", False),
            ("rural_2026_1", "2026-03-01", "2027-02-28", True), ("rural_2026_1", "2026-02-28", "2027-02-28", False),
            ("city_2026_6", "2026-02-28", "2027-02-28", False), ("rural_add", "2025-03-01", "2026-02-28", False),
        ]
        for variant, start, end, valid in cases:
            with self.subTest(variant=variant, start=start, end=end):
                form = ScoreRecordInputForm(item, data={
                    "institution": "예시학교", "variant": variant, "start_date": start, "end_date": end,
                })
                self.assertEqual(form.is_valid(), valid, form.errors)

    def test_job_training_ten_year_window(self):
        # Manual pages 8 and 28.
        code = "training_job"
        item = get_ruleset("jeonnam").ITEM_BY_CODE[code]
        for day, valid in [("2017-02-28", False), ("2017-03-01", True), ("2027-02-28", True), ("2027-03-01", False)]:
            with self.subTest(day=day):
                saved = record(code, event=date.fromisoformat(day), value="96", extra_value="60")
                self.assertEqual(item_score(code, [saved]) > 0, valid)
                self.assertEqual(notice(saved) == "", valid)
                form = ScoreRecordInputForm(item, data={"label": "연수", "event_date": day, "value": "96", "extra_value": "60"})
                self.assertEqual(form.is_valid(), valid)

    def test_work_performance_uses_2022_to_2026(self):
        # Manual page 7.
        code = "work_performance"
        records = [record(code, year=str(year), value=str(value)) for year, value in
                   [(2021, 100), (2022, 90), (2023, 91), (2024, 92), (2025, 93), (2026, 96)]]
        self.assertEqual(item_score(code, records), Decimal("93.69"))

    def test_youth_activity_runs_to_2027_assessment_date(self):
        code = "jeonnam_professional_activity"
        self.assertEqual(item_score(code, [record(code, "youth", *YEAR_2026)]), Decimal("0.0636"))

    def test_announced_later_changes_are_not_applied_yet(self):
        # Manual pages 39 and 44: these start with assessments after 2027-03-01.
        for code, variant, expected in [
            ("jeonnam_designated_research", "superintendent", "0.2004"),
            ("jeonnam_designated_research", "district", "0.1668"),
            ("jeonnam_residence", "solo", "0.0192"), ("jeonnam_residence", "family", "0.03"),
        ]:
            with self.subTest(code=code, variant=variant):
                summary = score_summary_from_records({code: [record(code, variant, *YEAR_2026)]}, region_code="jeonnam")
                self.assertEqual(summary["items"][code], Decimal(expected))


class Jeonnam2027ManualReviewTests(SimpleTestCase):
    """Corrections from comparing the calculator with the 2027 manual."""

    def test_scored_course_is_not_counted_as_completion(self):
        # Manual pages 27, 35 and 65-66.
        code = "training_job"
        courses = [record(code, event=date(2020 + index, 5, 1), value=value, extra_value="60")
                   for index, value in enumerate(["96", "92", "88", "80"])]
        for count, expected in [(1, "6"), (2, "12"), (3, "18"), (4, "18")]:
            with self.subTest(count=count):
                self.assertEqual(item_score(code, courses[:count]), Decimal(expected))
        marked = mark_selected_records(courses, code, region_code="jeonnam")
        self.assertEqual([entry.is_score_selected for entry in marked], [True, False, False, False])
        self.assertEqual([entry.is_completion_selected for entry in marked], [False, True, True, False])

    def test_work_years_are_chosen_by_weighted_total(self):
        # Manual pages 5 and 25.
        code = "work_performance"
        records = [record(code, year=str(2026 - index), value=value)
                   for index, value in enumerate(["96", "100", "95.99", "95.98", "95.97"])]
        self.assertEqual(item_score(code, records), Decimal("97.350"))
        marked = mark_selected_records(records, code, region_code="jeonnam")
        self.assertEqual([entry.score_weight_percent for entry in marked], [None, 34, 33, 33, None])
        rounding = [record(code, year=str(2026 - index), value=value) for index, value in enumerate(["99.99", "99", "99"])]
        self.assertEqual(item_score(code, rounding), Decimal("99.337"))
        self.assertEqual(item_score(code, []), 0)

    def test_qualification_floor_and_low_score_exclusion(self):
        # Manual page 27.
        code = "training_qualification"
        for value, expected, message in [("59.99", "0", "60% 미만"), ("60", "8.5", "80점으로"), ("79.99", "8.5", "80점으로"),
                                         ("80", "8.5", ""), ("100", "9", "")]:
            with self.subTest(value=value):
                entry = record(code, value=value)
                self.assertEqual(item_score(code, [entry]), Decimal(expected))
                self.assertIn(message, notice(entry)) if message else self.assertEqual(notice(entry), "")

    def test_job_training_below_sixty_is_not_counted(self):
        # Manual page 122, article 33(1).
        code = "training_job"
        good = record(code, event=date(2025, 5, 1), value="96", extra_value="60")
        low = [record(code, event=date(year, 5, 1), value="59.99", extra_value="60") for year in (2023, 2024)]
        self.assertEqual(item_score(code, [good, *low]), Decimal("6"))
        self.assertEqual(item_score(code, low), 0)
        self.assertIn("60% 미만", notice(low[0]))
        self.assertEqual(item_score(code, [record(code, event=date(2025, 5, 1), value="60", extra_value="60")]), Decimal("5.1"))

    def test_one_degree_counts_except_two_early_masters(self):
        # Manual pages 32-33.
        code = "training_research"
        cases = [
            (["score_1_5", "score_1"], "1.5"), (["score_1_5", "score_1_5", "score_3"], "3"),
            (["early_master_1_5", "early_master_1"], "2.5"), (["early_master_1_5", "early_master_1_5"], "3"),
            (["early_master_1", "early_master_1", "early_master_1"], "2"),
            (["early_master_1_5", "score_1_5"], "1.5"), (["early_master_1", "early_master_1", "score_3"], "3"),
        ]
        for variants, expected in cases:
            with self.subTest(variants=variants):
                self.assertEqual(item_score(code, [record(code, variant) for variant in variants]), Decimal(expected))

    def test_best_award_per_school_year(self):
        # Manual pages 31 and 33.
        code = "training_research"
        cases = [
            (date(2025, 5, 1), date(2026, 2, 28), "1.5"), (date(2025, 5, 1), date(2026, 3, 1), "2.25"),
            (date(2016, 1, 1), date(2017, 2, 28), "1.5"), (date(2016, 1, 1), date(2017, 3, 1), "2.25"),
            (date(2015, 1, 1), date(2015, 12, 31), "1.5"), (date(2015, 12, 31), date(2016, 1, 1), "2.25"),
            (None, None, "1.5"), (None, date(2025, 5, 1), "2.25"),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                awards = [record(code, "research_1_5", event=first), record(code, "research_0_75", event=second)]
                self.assertEqual(item_score(code, awards), Decimal(expected))
        same_year = [record(code, "research_0_75", event=date(2025, 5, 1)), record(code, "research_1_5", event=date(2025, 6, 1))]
        same_year = mark_selected_records(same_year, code, region_code="jeonnam")
        self.assertIn("같은 학년도", same_year[0].rule_notice)
        self.assertEqual(same_year[1].rule_notice, "")
        self.assertIn("입상일", notice(record(code, "research_1_5")))
        self.assertEqual(notice(record(code, "score_3")), "")

    def test_award_form_requires_date_but_degree_does_not(self):
        item = get_ruleset("jeonnam").ITEM_BY_CODE["training_research"]
        for variant, day, valid in [("research_1", "", False), ("research_1", "2025-05-01", True), ("score_1", "", True)]:
            with self.subTest(variant=variant, day=day):
                form = ScoreRecordInputForm(item, data={"label": "실적", "variant": variant, "event_date": day})
                self.assertEqual(form.is_valid(), valid, form.errors)

    def test_periods_stop_at_the_assessment_date(self):
        cases = [
            ("career_history", "base_ga"), ("common_research_school", ""), ("common_foreign_institution", ""),
            ("jeonnam_island_remote", "remote_ra"), ("jeonnam_leadership", "leadership_base"),
            ("jeonnam_designated_research", "superintendent"), ("jeonnam_professional_activity", "da"),
            ("jeonnam_residence", "solo"), (RURAL, "rural_2026_1"),
        ]
        for code, variant in cases:
            with self.subTest(code=code):
                within = record(code, variant, *YEAR_2026)
                beyond = record(code, variant, date(2026, 3, 1), date(2029, 2, 28))
                after = record(code, variant, date(2027, 3, 1), date(2027, 3, 31))
                self.assertGreater(item_score(code, [within]), 0)
                self.assertEqual(item_score(code, [beyond]), item_score(code, [within]))
                self.assertEqual(item_score(code, [after]), 0)
                self.assertEqual(notice(within), "")
                self.assertIn("2027.2.28.", notice(beyond))

    def test_future_career_does_not_reach_the_full_score(self):
        saved = record("career_history", "base_ga", date(2013, 3, 1), date(2028, 2, 29))
        self.assertEqual(item_score("career_history", [saved]), Decimal("59.724"))

    def test_dated_achievements_stop_at_the_assessment_date(self):
        cases = [("jeonnam_good_lesson", "school"), ("jeonnam_professional_activity", "certificate_1"),
                 ("training_research", "research_1")]
        for code, variant in cases:
            with self.subTest(code=code):
                self.assertGreater(item_score(code, [record(code, variant, event=date(2027, 2, 28))]), 0)
                late = record(code, variant, event=date(2027, 3, 1))
                self.assertEqual(item_score(code, [late]), 0)
                self.assertIn("2027.2.28.", notice(late))
        lesson = "jeonnam_good_lesson"
        self.assertEqual(item_score(lesson, [record(lesson, "school", event=date(2012, 5, 31))]), 0)
        self.assertEqual(item_score(lesson, [record(lesson, "school", event=date(2012, 6, 1))]), Decimal("0.06"))

    def test_yearly_achievements_use_recognized_years(self):
        for code, first, data in [("common_training_credit", 1998, {"value": "2"}), ("common_school_violence", 2013, {})]:
            for year, counted in [(first - 1, False), (first, True), (2026, True), (2027, False)]:
                with self.subTest(code=code, year=year):
                    saved = record(code, year=str(year), **data)
                    self.assertEqual(item_score(code, [saved]) > 0, counted)
                    self.assertEqual(notice(saved) == "", counted)

    def test_recognized_start_dates(self):
        # Manual pages 39 and 44.
        for code, variant, start, month in [
            ("jeonnam_designated_research", "district", date(2002, 3, 1), "0.0139"),
            ("jeonnam_designated_research", "superintendent", date(1973, 1, 1), "0.0167"),
            ("jeonnam_leadership", "leadership_supplement", date(2016, 3, 1), "0.003"),
            ("jeonnam_residence", "solo", date(2012, 6, 1), "0.0016"),
            ("jeonnam_residence", "family", date(2012, 6, 1), "0.0025"),
        ]:
            with self.subTest(code=code, variant=variant):
                early = record(code, variant, start.replace(year=start.year - 2), start.replace(day=28))
                exact = record(code, variant, start, start.replace(day=28))
                self.assertEqual(item_score(code, [early]), item_score(code, [exact]))
                month_long = record(code, variant, start, date(start.year, start.month, 30 if start.month == 6 else 31))
                self.assertEqual(item_score(code, [month_long]), Decimal(month))
                self.assertIn("인정 기간이 아니어서", notice(early))

    def test_professional_activity_periods(self):
        # Manual pages 40 and 41: a year outside the period scores nothing, a year across it scores the inside part.
        code = "jeonnam_professional_activity"
        cases = [
            ("ga", (2000, 3), (2002, 3)), ("na_subject", (2007, 1), (2009, 1)), ("na_multigrade", (2007, 1), (2009, 1)),
            ("na_vice_principal", (2010, 6), (2012, 6)), ("da", (2007, 1), (2009, 1)), ("ra_gifted", (2003, 3), (2005, 3)),
            ("ra_invention", (2007, 1), (2009, 1)), ("ah", (2007, 1), (2009, 1)), ("student_teacher", (2003, 3), (2005, 3)),
            ("youth", (2003, 3), (2005, 3)), ("leadership_extra", (2014, 3), (2016, 3)),
            ("na", (2007, 1), (2009, 1)), ("ra", (2003, 3), (2005, 3)), ("regular", (2000, 3), (2002, 3)),
        ]
        for variant, before, first in cases:
            with self.subTest(variant=variant, edge="start"):
                start = date(*first, 1)
                early = record(code, variant, date(*before, 1), date(*before, 28))
                exact = record(code, variant, start, start.replace(day=28))
                crossing = record(code, variant, date(*before, 1), start.replace(day=28))
                self.assertEqual(item_score(code, [early]), 0)
                self.assertGreater(item_score(code, [exact]), 0)
                self.assertEqual(item_score(code, [crossing]), item_score(code, [exact]))
                self.assertIn("이전 기간은 인정 기간이 아니어서", notice(early))
        for variant, last in [
            ("ga", date(2012, 5, 31)), ("na_subject", date(2012, 2, 29)), ("hospital", date(2008, 12, 31)),
            ("special_school", date(2008, 2, 29)), ("special_class", date(2008, 2, 29)), ("integrated_class", date(2008, 2, 29)),
        ]:
            with self.subTest(variant=variant, edge="end"):
                exact = record(code, variant, last.replace(day=1), last)
                crossing = record(code, variant, last.replace(day=1), date(2015, 2, 28))
                late = record(code, variant, date(2014, 3, 1), date(2015, 2, 28))
                self.assertGreater(item_score(code, [exact]), 0)
                self.assertEqual(notice(exact), "")
                self.assertEqual(item_score(code, [crossing]), item_score(code, [exact]))
                self.assertEqual(item_score(code, [late]), 0)
                self.assertIn("이후 기간은 인정 기간이 아니어서", notice(late))

    def test_professional_achievement_dates(self):
        # Manual pages 40 and 41.
        code = "jeonnam_professional_activity"
        for variant, first, last in [
            ("class_award", date(2009, 1, 1), date(2011, 12, 31)),
            ("it_certificate", date(1998, 1, 1), date(2013, 12, 31)),
            ("competition_gold", date(2005, 3, 1), date(2027, 2, 28)),
            ("competition_science_gold", date(2009, 1, 1), date(2027, 2, 28)),
            ("school_power", date(2014, 7, 1), date(2027, 2, 28)),
        ]:
            for day, counted in [(first - timedelta(1), False), (first, True), (last, True), (last + timedelta(1), False)]:
                with self.subTest(variant=variant, day=day):
                    saved = record(code, variant, event=day)
                    self.assertEqual(item_score(code, [saved]) > 0, counted)
                    self.assertEqual(notice(saved) == "", counted)
            undated = record(code, variant)
            self.assertGreater(item_score(code, [undated]), 0)
            self.assertIn("실적일을 입력해주세요", notice(undated))
            form = ScoreRecordInputForm(get_ruleset("jeonnam").ITEM_BY_CODE[code], data={"variant": variant})
            self.assertIn("event_date", form.errors)

    def test_split_groups_share_one_cap_and_old_records_ask_for_a_choice(self):
        code = "jeonnam_professional_activity"
        saved = [record(code, "na_multigrade", date(2013, 3, 1), date(2017, 2, 28)), record(code, "na", date(2018, 3, 1), date(2022, 2, 28))]
        self.assertEqual(item_score(code, saved), Decimal("0.5"))
        for variant in ("na", "ra"):
            self.assertIn("구분을 다시 선택", notice(record(code, variant, *YEAR_2026)))
            self.assertNotIn(variant, dict(get_ruleset("jeonnam").ITEM_BY_CODE[code]["fields"]["variant"]["choices"]))

    def test_class_award_and_it_certificate_count_once_each(self):
        # Manual pages 12 and 40.
        code = "jeonnam_professional_activity"
        for variant in ("class_award", "it_certificate"):
            with self.subTest(variant=variant):
                saved = [record(code, variant, event=date(2010, 5, 1)), record(code, variant, event=date(2011, 5, 1))]
                self.assertEqual(item_score(code, saved), Decimal("0.25"))
                saved = mark_selected_records(saved, code, region_code="jeonnam")
                self.assertEqual(saved[0].rule_notice, "")
                self.assertIn("1회만", saved[1].rule_notice)


class Jeonnam2027PageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="jeonnam-2027")
        Profile.objects.create(user=self.user, primary_region="jeonnam", area="jeonnam")
        self.portfolio = RegionPortfolio.objects.create(user=self.user, region="jeonnam")

    def test_saved_additional_record_can_be_regraded(self):
        self.client.force_login(self.user)
        saved = ScoreRecord.objects.create(
            user=self.user, portfolio=self.portfolio, scope="regional", category="regional_bonus", item_code=RURAL,
            institution="예시학교", start_date=date(2024, 3, 1), end_date=date(2026, 2, 28), input_data={"variant": "rural_add"},
        )
        url = reverse("calc:score_item", args=[RURAL])
        response = self.client.get(url)
        self.assertContains(response, "추가경력 구분이 없어져")
        self.assertContains(response, "없어진 구분")
        self.assertNotContains(response, 'value="rural_add"')
        self.assertRedirects(self.client.post(reverse("calc:edit_score_record", args=[RURAL, saved.pk]), {
            "institution": "예시학교", "start_date": "2024-03-01", "end_date": "2026-02-28", "variant": "rural_1",
        }), url)
        self.assertEqual(self.client.get(url).context["item_score"], Decimal("0.288"))

    def test_guest_2026_records_are_calculated_with_2027_rules(self):
        url = reverse("calc:guest_score_item", args=[RURAL])
        payload = {RURAL: [{"key": "saved", "start_date": "2018-03-01", "end_date": "2026-02-28",
                            "input_data": {"variant": "rural_1"}, "calculated_score": "0.85"}]}
        response = self.client.post(url, {"action": "hydrate", "guest_payload": json.dumps(payload)})
        self.assertEqual(response.context["item_score"], Decimal("1"))
        self.assertContains(response, 'data-guest-local-key="promotionCalculator.guestRecords.v1.jeonnam.2027"')
        self.assertContains(response, "promotionCalculator.guestRecords.v1.jeonnam.2026")

    def test_manual_checks_are_shown_to_members_and_guests(self):
        self.client.force_login(self.user)
        expected = {
            "career_history": "합쳐 15년", "work_performance": "87.5점", "training_qualification": "나누어 이수하여",
            "training_research": "2005년 1학기까지 입학", "jeonnam_professional_activity": "80% 이상",
            "jeonnam_good_lesson": "1개월 이내에 1회",
        }
        for code, text in expected.items():
            for route, client in (("calc:score_item", self.client), ("calc:guest_score_item", self.client_class())):
                with self.subTest(code=code, route=route):
                    response = client.get(reverse(route, args=[code]))
                    self.assertContains(response, "입력 전에 확인해 주세요")
                    self.assertContains(response, text)
        self.assertNotContains(self.client.get(reverse("calc:score_item", args=[RURAL])), "입력 전에 확인해 주세요")

    def test_member_sees_why_an_award_is_not_counted(self):
        self.client.force_login(self.user)
        url = reverse("calc:score_item", args=["training_research"])
        for label, variant in [("작은 대회", "research_0_75"), ("큰 대회", "research_1_5")]:
            self.assertRedirects(self.client.post(url, {"label": label, "variant": variant, "event_date": "2025-05-01"}), url)
        response = self.client.get(url)
        self.assertEqual(response.context["item_score"], Decimal("1.5"))
        self.assertContains(response, "같은 학년도의 연구대회 입상실적은", count=1)

    def test_reference_pages_show_2027_dates_and_manual(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("calc:resources"))
        self.assertContains(response, "2027. 2. 28.")
        self.assertContains(response, "calc/manuals/jeonnam-2027.pdf")
        self.assertContains(self.client.get(reverse("calc:korean_history")), "2027년 순위명부 작성 기준일: 2027. 3. 31.")
        self.client.post(reverse("calc:region_select"), {"region": "incheon", "action": "view"})
        self.assertContains(self.client.get(reverse("calc:korean_history")), "2026년 순위명부 작성 기준일: 교육청 원문 확인 필요")

    def test_resources_list_reference_files_only_for_jeonnam(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("calc:resources"))
        files = response.context["reference_files"]
        self.assertEqual(len(files), 2)
        for file in files:
            self.assertContains(response, file["static_path"])
            self.assertIsNotNone(finders.find(file["static_path"]))
        self.client.post(reverse("calc:region_select"), {"region": "seoul", "action": "view"})
        self.assertNotContains(self.client.get(reverse("calc:resources")), "함께 보는 자료")
