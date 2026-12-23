"""Tests for CLI argument validation (--picker-limit, --date-dir-pattern)."""

import unittest
from io import StringIO
from unittest.mock import patch

from ap_copy_master_to_blink.__main__ import EXIT_ERROR, main


class TestCliValidation(unittest.TestCase):
    """Bad option values are rejected before any processing."""

    def _run(self, *extra):
        argv = ["prog", "/lib", "/blink", *extra]
        with (
            patch("sys.argv", argv),
            patch(
                "ap_copy_master_to_blink.__main__.process_blink_directory"
            ) as mock_process,
            patch("sys.stderr", new_callable=StringIO) as err,
        ):
            try:
                code = main()
            except SystemExit as e:
                code = e.code
        return code, mock_process, err.getvalue()

    def test_picker_limit_zero_rejected(self):
        code, mock_process, _ = self._run("--picker-limit", "0")
        self.assertEqual(code, 2)
        mock_process.assert_not_called()

    def test_picker_limit_negative_rejected(self):
        code, mock_process, _ = self._run("--picker-limit", "-3")
        self.assertEqual(code, 2)
        mock_process.assert_not_called()

    def test_invalid_date_dir_pattern_returns_error(self):
        code, mock_process, err = self._run("--date-dir-pattern", "(unclosed")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("--date-dir-pattern", err)
        mock_process.assert_not_called()


if __name__ == "__main__":
    unittest.main()
