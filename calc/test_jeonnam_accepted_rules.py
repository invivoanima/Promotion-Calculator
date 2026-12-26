"""Accepted 2026 manual corrections, kept against the 2026 module after 2027 became active."""
import json
from datetime import date
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import Profile, RegionPortfolio, ScoreRecord
from .scoring.registry import ACTIVE_RULE_YEARS, get_ruleset
from .services import calculate_item_score, calculate_item_score_from_records, calculate_record_score, score_summary, score_summary_from_records


def record(code, variant="", start=None, end=None, **data):
    return ScoreRecord(item_code=code, start_date=start, end_date=end,
                       input_data={"variant": variant, **data})


def item_score(code, records, region="jeonnam"):
    return calculate_item_score_from_records(code, records, region_code=region)


def research_records():
    return {
        "common_research_school": [record("common_research_school", start=date(2010, 3, 1), end=date(2016, 2, 29))],
        "jeonnam_designated_research": [record("jeonnam_designated_research", "superintendent", date(2016, 3, 1), date(2021, 2, 28))],
    }


class Use2026RulesMixin:
    """Run against 2026 rules without leaving them in the shared ruleset cache."""

    def setUp(self):
        patcher = patch.dict(ACTIVE_RULE_YEARS, {"jeonnam": 2026})
        patcher.start()
        get_ruleset.cache_clear()
        self.addCleanup(get_ruleset.cache_clear)
        self.addCleanup(patcher.stop)
        super().setUp()


class AcceptedJeonnamRulesTests(Use2026RulesMixin, SimpleTestCase):
    def test_all_six_career_grades_receive_full_period_scores(self):
        for variant, start, expected in [
            ("base_ga", date(2011, 3, 1), "64"), ("base_na", date(2011, 3, 1), "60"),
            ("base_da", date(2011, 3, 1), "56"), ("excess_ga", date(2021, 3, 1), "6"),
            ("excess_na", date(2021, 3, 1), "5"), ("excess_da", date(2021, 3, 1), "4"),
        ]:
            with self.subTest(variant=variant):
                self.assertEqual(item_score("career_history", [record("career_history", variant, start, date(2026, 2, 28))]), Decimal(expected))

    def test_split_career_periods_and_short_period_rounding(self):
        records = [record("career_history", "base_ga", date(2011, 3, 1), date(2018, 2, 28)),
                   record("career_history", "base_ga", date(2018, 3, 1), date(2026, 2, 28))]
        self.assertEqual(item_score("career_history", records), Decimal("64"))
        short = record("career_history", "base_ga", date(2026, 2, 22), date(2026, 2, 28))
        self.assertEqual(calculate_record_score(short, region_code="jeonnam"), Decimal("0.0826"))
        self.assertEqual(item_score("career_history", [short]), Decimal("0.083"))

    def test_professional_limits_are_per_group_not_per_variant(self):
        code = "jeonnam_professional_activity"
        for records, expected in [
            ([record(code, "certificate_1"), record(code, "certificate_2")], "0.3"),
            ([record(code, "school_power", value="10")], "0.2"),
            ([record(code, "leadership_extra", date(2016, 3, 1), date(2026, 2, 28))], "0.25"),
            ([record(code, "special_school", date(2000, 3, 1), date(2006, 2, 28)),
              record(code, "special_class", date(2006, 3, 1), date(2008, 2, 29))], "0.5"),
            ([record(code, "competition_gold", value="2"), record(code, "competition_silver", value="2")], "0.5"),
        ]:
            with self.subTest(expected=expected, variants=[r.input_data["variant"] for r in records]):
                self.assertEqual(item_score(code, records), Decimal(expected))

    def test_separate_professional_groups_can_reach_overall_cap(self):
        code = "jeonnam_professional_activity"
        records = [record(code, variant, date(2009, 1, 1), date(2013, 12, 31)) for variant in ["da", "ra"]]
        self.assertEqual(item_score(code, records), Decimal("1"))
        legacy = record(code, "regular", date(2020, 3, 1), date(2026, 2, 28))
        self.assertEqual(item_score(code, [legacy]), Decimal("0.5"))
        self.assertEqual(legacy.input_data["variant"], "regular")
        prepared = get_ruleset("jeonnam").mark_selected_records([legacy], code)
        self.assertTrue(prepared[0].professional_legacy_unclassified)

    def test_rural_history_is_split_even_for_existing_modern_grade_records(self):
        code = "jeonnam_rural"
        self.assertEqual(item_score(code, [record(code, "rural_3", date(2012, 3, 1), date(2013, 2, 28))]), Decimal("0.1428"))
        self.assertEqual(item_score(code, [record(code, "rural_3", date(2012, 3, 1), date(2014, 2, 28))]), Decimal("0.2148"))
        self.assertEqual(item_score(code, [record(code, "rural_old", date(2000, 3, 1), date(2002, 2, 28))]), Decimal("0.2856"))
        self.assertEqual(item_score(code, [record(code, "rural_old", date(2013, 3, 1), date(2014, 2, 28))]), Decimal("0"))

    def test_youth_history_splits_at_rate_boundary_and_keeps_input_unchanged(self):
        code = "jeonnam_professional_activity"
        old = record(code, "youth", date(2010, 3, 1), date(2011, 2, 28))
        boundary = record(code, "youth", date(2012, 5, 1), date(2012, 6, 30))
        self.assertEqual(item_score(code, [old]), Decimal("0.126"))
        self.assertEqual(item_score(code, [boundary]), Decimal("0.0158"))
        self.assertEqual((boundary.start_date, boundary.end_date), (date(2012, 5, 1), date(2012, 6, 30)))

    def test_research_combined_limit_and_local_independence(self):
        summary = score_summary_from_records(research_records(), region_code="jeonnam")
        self.assertEqual(summary["items"]["common_research_school"], Decimal("1"))
        self.assertEqual(summary["items"]["jeonnam_designated_research"], Decimal("0.25"))
        self.assertEqual(summary["total"], Decimal("1.25"))
        for code in ("incheon", "gwangju", "gyeonggi"):
            self.assertFalse(getattr(get_ruleset(code), "SUMMARY_ADJUSTED_ITEMS", ()))

    def test_nomination_coefficient_and_empty_input_are_preserved(self):
        code = "training_qualification"
        self.assertEqual(item_score(code, [record(code, value="90")]), Decimal("8.75"))
        self.assertEqual(item_score(code, []), Decimal("0"))
        self.assertEqual(score_summary_from_records({}, region_code="jeonnam")["total"], 0)


class AcceptedJeonnamPageTests(Use2026RulesMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user(username="accepted-rules")
        Profile.objects.create(user=self.user, primary_region="jeonnam", area="jeonnam")
        self.portfolio = RegionPortfolio.objects.create(user=self.user, region="jeonnam")

    def test_member_research_item_page_matches_summary_after_common_record_edits(self):
        for code, records in research_records().items():
            for obj in records:
                obj.user = self.user
                obj.portfolio = self.portfolio
                obj.scope = "regional"
                obj.category = get_ruleset("jeonnam").ITEM_BY_CODE[code]["category"]
                obj.calculated_score = Decimal("999")  # Ignore stale stored calculations.
                obj.save()
        self.client.force_login(self.user)
        code = "jeonnam_designated_research"
        url = reverse("calc:score_item", args=[code])
        response = self.client.get(url)
        self.assertEqual(response.context["item_score"], Decimal("0.25"))
        self.assertEqual(calculate_item_score(self.user, code, self.portfolio), Decimal("0.25"))
        self.assertEqual(score_summary(self.user, self.portfolio)["total"], Decimal("1.25"))
        ScoreRecord.objects.filter(user=self.user, item_code="common_research_school").delete()
        self.assertEqual(self.client.get(url).context["item_score"], Decimal("1.002"))

    def test_guest_research_page_and_total_use_same_combined_limit(self):
        payload = {}
        for code, records in research_records().items():
            payload[code] = [{"key": code, "start_date": records[0].start_date.isoformat(),
                              "end_date": records[0].end_date.isoformat(), "input_data": records[0].input_data}]
        data = {"action": "hydrate", "guest_payload": json.dumps(payload)}
        response = self.client.post(reverse("calc:guest_score_item", args=["jeonnam_designated_research"]), data)
        self.assertEqual(response.context["item_score"], Decimal("0.25"))
        response = self.client.post(reverse("calc:guest_score_index"), data)
        self.assertEqual(response.context["summary"]["total"], Decimal("1.25"))
        self.assertFalse(ScoreRecord.objects.exists())

    def test_professional_new_group_saves_and_legacy_warning_is_visible(self):
        self.client.force_login(self.user)
        url = reverse("calc:score_item", args=["jeonnam_professional_activity"])
        data = {"variant": "da", "start_date": "2025-03-01", "end_date": "2026-02-28"}
        self.assertRedirects(self.client.post(url, data), url, fetch_redirect_response=False)
        self.assertEqual(self.client.get(url).context["item_score"], Decimal("0.126"))
        obj = ScoreRecord.objects.get(user=self.user)
        obj.input_data = {"variant": "regular"}
        obj.save()
        self.assertContains(self.client.get(url), "기존 미분류 기록입니다")
