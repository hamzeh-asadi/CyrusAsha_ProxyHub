from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cyrusasha_proxyhub.app import main


class ApplicationCliTests(unittest.TestCase):
    def test_version_is_safe_when_windowed_runtime_has_no_console(self):
        with patch("sys.stdout", None), patch("sys.stderr", None):
            self.assertEqual(main(["--version"]), 0)

    def test_bundled_self_test_starts_and_stops_a_loopback_listener(self):
        with tempfile.TemporaryDirectory() as tempdir:
            config_path = Path(tempdir) / "config.json"
            self.assertEqual(main(["--self-test", "--config", str(config_path)]), 0)
            self.assertTrue(config_path.exists())


if __name__ == "__main__":
    unittest.main()
