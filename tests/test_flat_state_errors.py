"""Tests for load_state handling of unreadable state files."""

import tempfile
import unittest
from pathlib import Path

from ap_copy_master_to_blink.flat_state import load_state


class TestLoadStateErrors(unittest.TestCase):
    def test_invalid_yaml_warns_and_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.yaml"
            path.write_text("key: [unclosed", encoding="utf-8")
            with self.assertLogs("ap_copy_master_to_blink.flat_state", "WARNING"):
                self.assertEqual(load_state(path), {})

    def test_undecodable_file_warns_and_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.yaml"
            path.write_bytes(b"\xff\xfe\x00bad")
            with self.assertLogs("ap_copy_master_to_blink.flat_state", "WARNING"):
                self.assertEqual(load_state(path), {})


if __name__ == "__main__":
    unittest.main()
