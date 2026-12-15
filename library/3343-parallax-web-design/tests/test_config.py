"""Tests for scripts/config.py — parallax.config.json validation and precedence."""

from __future__ import annotations

import argparse
import json
import tempfile
import unittest
from pathlib import Path

from helpers import REPO  # noqa: F401  (sets sys.path)

from config import ConfigError, apply_config, load_config, runtime_options


def write_cfg(tmp: Path, data: dict) -> Path:
    p = tmp / "parallax.config.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def make_args(**overrides) -> argparse.Namespace:
    base = dict(config=None, polish=None, format=None, quality=None,
                poster_frame=None, max_output_bytes=None, contact_sheet=False)
    base.update(overrides)
    return argparse.Namespace(**base)


class TestConfig(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def test_missing_file_is_fine(self):
        self.assertEqual(load_config(None), {})

    def test_explicit_missing_file_errors(self):
        with self.assertRaises(ConfigError):
            load_config(self.tmp / "nope.json")

    def test_unknown_key_actionable_error(self):
        p = write_cfg(self.tmp, {"polissh": "wow"})
        with self.assertRaisesRegex(ConfigError, "unknown key 'polissh'.*Valid keys"):
            load_config(p)

    def test_invalid_value_actionable_error(self):
        p = write_cfg(self.tmp, {"polish": "ultra"})
        with self.assertRaisesRegex(ConfigError, "invalid value for 'polish'"):
            load_config(p)

    def test_invalid_json_error(self):
        p = self.tmp / "parallax.config.json"
        p.write_text("{not json", encoding="utf-8")
        with self.assertRaisesRegex(ConfigError, "not valid JSON"):
            load_config(p)

    def test_cli_overrides_config(self):
        p = write_cfg(self.tmp, {"polish": "quick", "quality": 70})
        args = make_args(config=p, polish="wow")  # CLI set polish explicitly
        apply_config(args)
        self.assertEqual(args.polish, "wow")     # CLI wins
        self.assertEqual(args.quality, 70)       # config fills the gap

    def test_config_fills_defaults(self):
        p = write_cfg(self.tmp, {"format": "jpg", "posterFrame": 12, "contactSheet": True})
        args = make_args(config=p)
        apply_config(args)
        self.assertEqual(args.format, "jpg")
        self.assertEqual(args.poster_frame, 12)
        self.assertTrue(args.contact_sheet)

    def test_recon_key_validation(self):
        p = write_cfg(self.tmp, {"recon": {"bogus": 1}})
        with self.assertRaisesRegex(ConfigError, "unknown recon key"):
            load_config(p)

    def test_runtime_options_subset(self):
        cfg = {"polish": "wow", "dprCap": 1.5, "networkConcurrency": 2,
               "preload": {"ahead": 6, "behind": 2}, "motion": "reduced"}
        rt = runtime_options(cfg)
        self.assertEqual(set(rt), {"dprCap", "networkConcurrency", "preload", "motion"})


if __name__ == "__main__":
    unittest.main()
