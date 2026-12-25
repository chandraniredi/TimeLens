"""Compare joint omissions with the annual choices and individual omissions."""
import unittest

import numpy as np

from overlap import Overlap
from robust import SEVEN
from study_data import FOLDER
from study_report import read


class OverlapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = Overlap()

    def test_single_and_joint_deletions(self):
        s = self.study
        base = s.trial("1998-01", 0)[1]
        self.assertAlmostEqual(base, -0.00749023728)
        saved = read(FOLDER/"stability"/"omissions.csv")
        self.assertEqual((len(saved), len(s.uses)), (288, 156))
        # The fits are frozen, so changes from distinct decisions add.
        expected = dict.fromkeys(s.uses, base)
        for r in saved:
            year = int(r["year"])
            ids, gap = s.trial(r["omitted"], 1, year)
            winners = [SEVEN[k] for k in ids[s.years.index(year)]]
            self.assertEqual(winners, [r["original"], r["refreshed"]])
            self.assertAlmostEqual(gap, float(r["gap"]))
            expected[r["omitted"]] += float(r["gap"]) - base
        for month, joint in expected.items():
            self.assertAlmostEqual(s.trial(month, 1)[1], joint)
        self.assertEqual(sum(float(r["gap"]) > 0 for r in saved), 8)
        self.assertEqual(sum(g > 0 for g in expected.values()), 4)
        self.assertAlmostEqual(expected["1998-01"], -0.00273411949)

    def test_weight_crossings(self):
        s = self.study
        self.assertEqual(sum(any(s.reversals(m)) for m in s.uses), 9)
        ((lo, hi, gap),) = s.reversals("1998-07")
        np.testing.assert_allclose([lo, hi, gap], [.0842692564, .2193038405, .0017502134], atol=1e-8)
        for fraction, expected in [(0, -.00749024), (.1, .00175021), (.25, -.00273412), (1, -.00273412)]:
            self.assertAlmostEqual(s.trial("1998-07", fraction)[1], expected)
