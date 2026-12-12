"""Outage edits compare exact, confirmed intervals of delivered daily images."""

from copy import deepcopy
from datetime import datetime
from io import BytesIO
import sqlite3
import unittest

from PIL import Image, ImageColor
from test_schedule_day_image import dated_grid
from schedule_diff import changes_between, day_snapshot, image_comparison
from schedule_image import CHANGE_COLORS, COLORS, GRID_LEFT, GRID_RIGHT, GRID_TOP, PAGE_WIDTH, KYIV
from schedule_image_state import ScheduleImageStore
from schedule_pages import render_page, select_page


def grid(*outages, date="2026-11-05"):
    data = dated_grid(date)
    row = data["days"][0]["rows"][0]
    end = len(data["days"][0]["slots"]) * 30
    parts, cursor = [], 0
    for a, b in outages:
        if a > cursor:
            parts.append(dict(start=cursor, end=a, kind="clear"))
        parts.append(dict(start=a, end=b, kind="outage"))
        cursor = b
    if cursor < end:
        parts.append(dict(start=cursor, end=end, kind="clear"))
    row["segments"] = parts
    row["cells"] = ["clear"] * len(row["cells"])
    return data


def snap(data):
    return day_snapshot(data, 0)


class ScheduleDiffTests(unittest.TestCase):
    def test_partial_hour_move_marks_only_changed_portions(self):
        self.assertEqual(
            changes_between(snap(grid((720, 900))), snap(grid((735, 930)))),
            {
                "GPV1.1": [
                    dict(start=720, end=735, kind="removed"),
                    dict(start=900, end=930, kind="added"),
                ]
            },
        )

    def test_complete_cancellation_and_new_outage(self):
        self.assertEqual(
            changes_between(snap(grid((0, 1440))), snap(grid()))["GPV1.1"],
            [dict(start=0, end=1440, kind="removed")],
        )
        self.assertEqual(
            changes_between(snap(grid()), snap(grid((1435, 1440))))["GPV1.1"],
            [dict(start=1435, end=1440, kind="added")],
        )

    def test_no_false_changes_for_first_image_other_date_axis_or_timezone(self):
        current = snap(grid())
        self.assertEqual(changes_between(None, current), {})
        for key, value in (("date", "2026-11-06"), ("axis", []), ("time_zone", "different")):
            old = snap(grid((720, 900)))
            old[key] = value
            self.assertEqual(changes_between(old, current), {})

    def test_unknown_possible_forecast_not_treated_as_cancellation_or_addition(self):
        for kind in ("unknown", "possible", "forecast", "forecast_clear"):
            data = grid((0, 1440))
            data["days"][0]["rows"][0]["segments"][0]["kind"] = kind
            for confirmed in (grid(), grid((0, 1440))):
                self.assertEqual(changes_between(snap(data), snap(confirmed)), {})
                self.assertEqual(changes_between(snap(confirmed), snap(data)), {})

    def test_groups_are_joined_by_id_not_row_position_or_selected_group(self):
        old = grid((720, 900))
        new = grid((735, 900))
        old["days"][0]["rows"].append(dict(deepcopy(old["days"][0]["rows"][0]), id="GPV2.1"))
        new["days"][0]["rows"].insert(0, dict(deepcopy(new["days"][0]["rows"][0]), id="GPV3.1"))
        new["days"][0]["rows"][1].update(selected=False, home=False)
        self.assertEqual(list(changes_between(snap(old), snap(new))), ["GPV1.1"])

    def test_canonical_snapshot_ignores_representation_and_publication_metadata(self):
        old = grid()
        new = deepcopy(old)
        new["days"][0]["rows"][0]["segments"] = [
            dict(start=0, end=720, kind="clear"),
            dict(start=720, end=1440, kind="clear"),
        ]
        new.update(verified_at="different", source_updated_at="different")
        new["days"][0]["rows"][0]["home"] = False
        self.assertEqual(snap(new), snap(old))

    def test_dst_days_have_exact_elapsed_minute_comparisons(self):
        for date, duration in (("2026-10-25", 1500), ("2026-03-29", 1380)):
            old = grid((duration - 30, duration), date=date)
            new = grid((duration - 15, duration), date=date)
            self.assertEqual(
                changes_between(snap(old), snap(new))["GPV1.1"],
                [dict(start=duration - 30, end=duration - 15, kind="removed")],
            )

    def test_repeat_keeps_highlights_next_change_replaces_baseline(self):
        a, b, c = snap(grid((720, 900))), snap(grid((735, 900))), snap(grid((735, 930)))
        record = dict(binding="same", snapshot=b, baseline=a)
        changes, baseline = image_comparison(record, b, "same")
        self.assertEqual(baseline, a)
        self.assertEqual(changes, changes_between(a, b))
        changes, baseline = image_comparison(record, c, "same")
        self.assertEqual(baseline, b)
        self.assertEqual(changes, changes_between(b, c))
        self.assertEqual(image_comparison(record, c, "another"), ({}, None))

    def test_snapshot_does_not_mutate_original_and_rejects_duplicate_ids(self):
        data = grid((720, 900))
        original = deepcopy(data)
        state = snap(data)
        state["rows"]["GPV1.1"][0]["kind"] = "unknown"
        self.assertEqual(data, original)
        data["days"][0]["rows"] *= 2
        with self.assertRaises(ValueError):
            snap(data)

    def test_render_colours_exact_ranges_and_keeps_normal_outage_colour(self):
        old, new = grid((720, 900)), grid((735, 930))
        png = render_page(
            select_page(new),
            now=datetime(2026, 11, 5, 0, tzinfo=KYIV),
            changes=changes_between(snap(old), snap(new)),
        )
        image = Image.open(BytesIO(png))

        def pixel(minute):
            x = round(GRID_LEFT + minute / 1440 * (PAGE_WIDTH - GRID_LEFT - GRID_RIGHT))
            return image.getpixel((x, GRID_TOP + 26))

        self.assertEqual(pixel(723), ImageColor.getrgb(CHANGE_COLORS["removed"]))
        self.assertEqual(pixel(913), ImageColor.getrgb(CHANGE_COLORS["added"]))
        self.assertEqual(pixel(811), ImageColor.getrgb(COLORS["outage"]))
        self.assertEqual(pixel(943), ImageColor.getrgb(COLORS["clear"]))

    def test_store_comparisons_isolated_and_tomorrow_lookup_preserves_today(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        store = ScheduleImageStore(db)
        a, b = snap(grid((720, 900))), snap(grid((735, 900)))
        store.remember(
            "123", "profile", "2026-11-05", "binding", [44], ["GPV1.1"], snapshot=b, baseline=a
        )
        self.assertIsNone(store.get("123", "profile", "2026-11-06"))
        self.assertIsNone(store.get("456", "profile", "2026-11-05"))
        self.assertIsNone(store.get("123", "other", "2026-11-05"))
        record = ScheduleImageStore(db).get("123", "profile", "2026-11-05")
        self.assertEqual(record["snapshot"], b)
        self.assertEqual(record["baseline"], a)
        self.assertEqual(image_comparison(record, b, "binding")[0], changes_between(a, b))
