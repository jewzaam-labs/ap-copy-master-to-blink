"""Tests for date-directory search bounds, fallback warning and cutoff cascade."""

import unittest
from pathlib import Path
from unittest.mock import patch

from ap_copy_master_to_blink.flat_batch_selection import pre_prompt_flat_selections
from ap_copy_master_to_blink.path_utils import get_date_directory


class TestDateDirectoryBounds(unittest.TestCase):
    def test_search_does_not_leave_blink_dir(self):
        blink = Path("/data/DATE_2025-01-01/blink")
        lights = blink / "M31" / "FILTER_L"
        with self.assertLogs("ap_copy_master_to_blink.path_utils", "WARNING"):
            result = get_date_directory(lights, r"^DATE_.*", stop_at=blink)
        self.assertEqual(result, lights)

    def test_match_inside_blink_dir_still_found(self):
        blink = Path("/data/blink")
        date_dir = blink / "M31" / "DATE_2025-01-01"
        result = get_date_directory(date_dir / "FILTER_L", r"^DATE_.*", stop_at=blink)
        self.assertEqual(result, date_dir)

    def test_fallback_logs_warning(self):
        with self.assertLogs("ap_copy_master_to_blink.path_utils", "WARNING"):
            get_date_directory(Path("/a/b/c"), r"^DATE_.*")


class TestCutoffCascade(unittest.TestCase):
    @patch("ap_copy_master_to_blink.flat_batch_selection.determine_required_masters")
    def test_exact_match_date_advances_cutoff_before_later_prompts(self, mock_det):
        mock_det.return_value = {"MASTER FLAT": "flat.xisf"}
        light = {"x": "y"}
        key = (None,) * 7 + ("2025-02-01",)
        state: dict = {}
        with patch(
            "ap_copy_master_to_blink.flat_batch_selection.TYPE_MASTER_FLAT",
            "MASTER FLAT",
        ):
            pre_prompt_flat_selections(
                Path("/lib"),
                {key: [light]},
                {"2025-02-01": {"L"}},
                "/blink",
                state,
                False,
                False,
                5,
            )
        self.assertEqual(state, {"/blink": "2025-02-01"})


if __name__ == "__main__":
    unittest.main()
