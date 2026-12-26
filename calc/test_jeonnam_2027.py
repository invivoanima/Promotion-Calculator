"""Jeonnam 2027 changes, checked against the printed pages of the 2027 manual."""
import json
from datetime import date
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
    def test_only_jeonnam_moves_to_2027(self):
        self.assertEqual({code for code in REGION_CODES if ACTIVE_RULE_YEARS[code] != 2026}, {"jeonnam"})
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

    def test_reference_pages_show_2027_dates_and_manual(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("calc:resources"))
        self.assertContains(response, "2027. 2. 28.")
        self.assertContains(response, "calc/manuals/jeonnam-2027.pdf")
        self.assertContains(self.client.get(reverse("calc:korean_history")), "2027년 순위명부 작성 기준일: 2027. 3. 31.")
        self.client.post(reverse("calc:region_select"), {"region": "seoul", "action": "view"})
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
