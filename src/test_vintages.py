from datetime import datetime
from dataclasses import replace
import unittest

from audit import load, month
from models import History
from vintages import latest_known, mean_absolute_difference as mad


class Vintages(unittest.TestCase):
    def test_november_and_later_revisions(self):
        rows = [(e.published, e.value) for e in load() if month(e.index) == "2009-11"]
        self.assertEqual(latest_known(rows[::-1], datetime.fromisoformat("2009-12-04T09:00:00-05:00")), -11)
        self.assertEqual(latest_known(rows, datetime.fromisoformat("2010-01-08T13:30:00+00:00")), 4)
        with self.assertRaises(ValueError):
            latest_known(rows, datetime.fromisoformat("2009-12-04T13:29:59+00:00"))

    def test_conflicting_release(self):
        e = load()[0]
        with self.assertRaisesRegex(ValueError, "Duplicate timestamp"):
            History([e, replace(e, release=2, value=123)], e.published)

    def test_direction(self):
        self.assertEqual([mad([y], [106]) - mad([y], [90]) for y in [95,110]], [6,-16])

    def test_sensitivity_and_accuracy(self):
        a, b = [[w*x+10 for x in [100,120]] for w in [0.9,0.3]]
        self.assertEqual([mad(v[:1], v[1:]) for v in [a,b]], [18,6])
        for y in (95,110):
            for av, bv in zip(a,b,strict=True):
                self.assertLess(abs(av-y), abs(bv-y))

    def test_unequal_length(self):
        with self.assertRaises(ValueError):
            mad([1,2],[1])
