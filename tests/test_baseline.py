"""Regression checks for the standalone notebook and the IBM sample loader."""

import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from scripts import fetch_data

ROOT = Path(__file__).resolve().parents[1]


class ThresholdTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Test the exact cell students run, without maintaining a second implementation.
        notebook = json.loads((ROOT / "TelcoChurn.ipynb").read_text(encoding="utf-8"))
        (cell,) = (c for c in notebook["cells"] if c["id"] == "threshold")
        namespace = {"np": np}
        exec("".join(cell["source"]), namespace)  # noqa: S102 - trusted repo cell, like CI
        cls.choose = staticmethod(namespace["choose_threshold"])

    def test_boundary_cases(self):
        cases = [
            ([1, 1, 0, 0], [0.5] * 4, 4, 4),
            ([1, 0, 0], [1, 0.9, 0.1], 1, 1),
            ([0, 0, 0], [1, 0.5, 0.1], 0, 0),
            ([1, 1, 0, 0, 0, 0], [0.9] + [0.6] * 5, 1, 6),
            ([1, 0, 1, 0, 0], [0.95, 0.85, 0.55, 0.45, 0.05], 3, 3),
        ]
        for y, p, contacts, cost in cases:
            with self.subTest(y=y, p=p):
                cutoff, actual = self.choose(y, p)
                self.assertEqual((sum(np.array(p) >= cutoff), actual), (contacts, cost))

    def test_decimal_cost_tie(self):
        cutoff, cost = self.choose([1, 0, 0], [0.8] * 3, 0.3, 0.9)
        self.assertEqual((cutoff, cost), (np.inf, 0.9))

    def test_against_exhaustive_search(self):
        rng = np.random.default_rng(42)
        for _ in range(100):
            labels = rng.integers(0, 2, size=15)
            scores = rng.integers(0, 6, size=15) / 5
            contact, missed = rng.integers(0, 10, size=2)
            options = []
            for threshold in [np.inf, *np.unique(scores)]:
                flags = scores >= threshold
                cost = contact * flags.sum() + missed * labels[~flags].sum()
                options.append((cost, flags.sum()))
            cutoff, actual = self.choose(labels, scores, contact, missed)
            self.assertEqual((actual, (scores >= cutoff).sum()), min(options))

    def test_invalid_inputs(self):
        for y, p in [([], []), ([1], []), ([2], [0.2]), ([1], [np.nan]), ([0], [1.1])]:
            with self.assertRaises(ValueError):
                self.choose(y, p)
        with self.assertRaises(ValueError):
            self.choose([1], [0.5], contact_cost=-1)


class DownloadTests(unittest.TestCase):
    def test_reject_invalid_download_and_preserve_existing_file(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / "sample.csv"
            with (
                patch.object(fetch_data, "TARGET", target),
                patch.object(
                    fetch_data, "urlopen", return_value=io.BytesIO(b"bad download")
                ) as request,
            ):
                with self.assertRaises(ValueError):
                    fetch_data.main()
                self.assertFalse(target.exists())
                target.write_bytes(b"local edits")
                with self.assertRaises(ValueError):
                    fetch_data.main()
                request.assert_called_once()
                self.assertEqual(target.read_bytes(), b"local edits")
