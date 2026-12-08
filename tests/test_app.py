from __future__ import annotations

import unittest
from unittest.mock import patch

from cyrusasha_proxyhub.app import main


class ApplicationCliTests(unittest.TestCase):
    def test_version_is_safe_when_windowed_runtime_has_no_console(self):
        with patch("sys.stdout", None), patch("sys.stderr", None):
            self.assertEqual(main(["--version"]), 0)


if __name__ == "__main__":
    unittest.main()
