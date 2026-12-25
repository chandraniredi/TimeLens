"""Run with python -m unittest discover -s src -v."""
import unittest
from dataclasses import replace
from datetime import datetime

from audit import load, cutoff, check_reports, read, month
from models import replay, select, History, RULES
from run import STARTS


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()

    def test_source_count_and_calendar(self):
        self.assertEqual(len({r.published for r in self.data}), 110)
        self.assertEqual(len(self.data), 324)
        self.assertEqual(cutoff(self.data, 107).isoformat(), "2012-12-07T09:00:00-05:00")

    def test_source_conflicts_stop(self):
        for i, column, wrong in ((0,"sa_level_t_k","11"), (75,"summary_change_t_k","123456"),
                                  (11,"next_scheduled_date","2007-01-01"), (106,"zone_header","EDT")):
            reports = read("reports.csv")
            reports[i][column] = wrong
            with self.assertRaises(ValueError):
                check_reports(reports, read("revisions.csv"))

    def variants(self, t):
        at = cutoff(self.data, t)
        yield tuple(e for e in self.data if e.published<=at)
        for v in (None, -987654):
            yield tuple(replace(e, value=v) if e.published>at else e for e in self.data)
        yield tuple(reversed(self.data))

    def test_no_future_in_predictions(self):
        for t in range(48,108):
            expected = replay(self.data,t)
            for data in self.variants(t):
                self.assertEqual(replay(data,t),expected)

    def test_no_future_in_selection(self):
        for t in STARTS:
            expected = select(self.data,t)
            for data in self.variants(t):
                self.assertEqual(select(data,t),expected)

    def test_numeric_positive_control(self):
        t=101  # June 2012
        f=replay(self.data,t)
        self.assertEqual((f["persistence"],f["mean2"]), (69,73))
        shifted = tuple(replace(e,value=89) if (e.index,e.release)==(100,1) else e for e in self.data)
        g=replay(shifted,t)
        self.assertEqual((g["persistence"],g["mean2"]),(89,83))
        self.assertNotEqual(f["ridge2"],g["ridge2"])

    def test_incomplete_inputs_fail(self):
        anchor=next(e for e in self.data if (e.index,e.release)==(100,1))
        with self.assertRaises(ValueError):
            replay(self.data+(anchor,), 101)
        with self.assertRaises(ValueError):
            replay(tuple(e for e in self.data if e!=anchor),101)
        with self.assertRaises(ValueError):
            History(self.data,datetime(2012,1,1))

    def test_no_substitution_of_future_third_release(self):
        at = cutoff(self.data, 96)
        h = History(self.data,at)
        self.assertEqual(h.features(95,"original"),(120,100))
        self.assertEqual(h.features(95,"refreshed"),(100,112))
        self.assertEqual(h.features(96,"original"),h.features(96,"refreshed"))

    def test_pilot_maes(self):
        fs=[replay(self.data,t) for t in range(96,108)]
        for version, totals in [(1,(487,546)),(3,(617,829))]:
            y={r.index:r.value for r in self.data if r.release==version}
            for m,total in zip(RULES,totals):
                self.assertEqual(sum(abs(f[m]-y[i+96]) for i,f in enumerate(fs)),total)

    def test_known_windows(self):
        answers=[("persistence","mean2"),("ridge2","ridge2"),("ar1","ar1")]
        for t,pair in zip(STARTS,answers):
            winners,scores,rows=select(self.data,t)
            self.assertEqual((winners["original"],winners["refreshed"]),pair)
            self.assertEqual(len(rows),96)
            self.assertTrue(all(r["validation_month"]<month(t) for r in rows))

    def test_same_measurements_same_selection(self):
        first={r.index:r.value for r in self.data if r.release==1}
        no_revisions=tuple(replace(e,value=first[e.index]) for e in self.data)
        for t in STARTS:
            winners,scores,trace=select(no_revisions,t)
            self.assertEqual(scores["original"],scores["refreshed"])
            self.assertEqual(winners["original"],winners["refreshed"])
            self.assertEqual(max(r["abs_shift_k"] for r in trace),0)


if __name__=="__main__":
    unittest.main()
