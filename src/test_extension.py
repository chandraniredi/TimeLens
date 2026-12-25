import unittest
from dataclasses import replace
from datetime import timedelta

from audit import cutoff, read, month
from extended_audit import BOUND, START, STOP, archive, reconcile
from models import History, select
from operational import forecast, replay_period
from diagnostic import effects, score


class ExtensionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = archive()

    def test_lineage_and_freshness(self):
        rows = {(e.index, e.release): e for e in self.data}
        self.assertEqual(len(rows), 756)
        self.assertEqual(len({e.source.split("#")[0] for e in self.data}), 254)
        for t in range(START, STOP):
            at = cutoff(self.data, t)
            self.assertEqual(at.strftime("%Y-%m"), month(t))
            self.assertEqual(rows[t-1, 1].published, rows[t-2, 2].published)
            self.assertLess(at, rows[t, 1].published)
            self.assertLess(rows[t, 1].published, rows[t, 2].published)
            self.assertLess(rows[t, 2].published, rows[t, 3].published)

    def test_known_timing_exceptions(self):
        self.assertEqual(cutoff(self.data, 117).isoformat(), "2013-10-22T09:00:00-04:00")
        self.assertEqual(cutoff(self.data, 196).isoformat(), "2020-05-12T09:00:00-04:00")
        self.assertEqual(sum(e.published == BOUND for e in self.data), 3)
        old = History(self.data, BOUND-timedelta(days=3))
        for key in ((195, 1), (194, 2), (193, 3)):
            self.assertNotIn(key, old.rows)
        self.assertEqual(History(self.data, BOUND).features(196, "original"), (-20537, -881))

    def test_source_tampering(self):
        for file, i, key, wrong in (("reports", 0, "summary_change_t_k", "89"),
                                    ("reports", 1, "newest_month", "2013-03"),
                                    ("reports", 5, "next_scheduled_date", "2013-10-06"),
                                    ("revisions", 128, "third_minus_second_k", "-37"),
                                    ("revisions", 1, "third_k", "100")):
            a, b = read("extension_reports.csv"), read("extension_revisions.csv")
            (a if file == "reports" else b)[i][key] = wrong
            with self.assertRaises(ValueError):
                reconcile(read("reports.csv"), a, b)

    def test_forecast_boundary_and_control(self):
        t = START
        at = cutoff(self.data, t)
        eligible = tuple(e for e in self.data if e.published <= at)
        with self.assertRaises(ValueError):
            forecast(self.data, t, at)
        with self.assertRaises(ValueError):
            forecast(eligible, t, at + timedelta(hours=1))
        a = forecast(eligible, t, at)
        shifted = tuple(replace(e, value=e.value+70) if (e.index,e.release)==(t-1,1)
                        else e for e in eligible)
        b = forecast(shifted, t, at)
        self.assertEqual(b["persistence"]-a["persistence"], 70)
        self.assertEqual(b["mean2"]-a["mean2"], 35)
        self.assertNotEqual(a["ridge2"], b["ridge2"])
        self.assertNotEqual(a["eligible_sha256"], b["eligible_sha256"])

    def test_future_invariance_and_order(self):
        for start in (108, 192, 240):
            at = cutoff(self.data, start)
            past = tuple(e for e in self.data if e.published <= at)
            expected = replay_period(past, start, start+1)
            for new in (None, 999999):
                stream = tuple(replace(e, value=new) if e.published > at else e
                               for e in reversed(self.data))
                self.assertEqual(replay_period(stream, start, start+1), expected)
                self.assertEqual(select(stream, start)[2], expected[1])

    def test_historical_training_features_ignore_other_vintages(self):
        original, *_ = replay_period(self.data, START, START+1)
        altered = tuple(replace(e, value=e.value+1234) if e.release == 3 else e for e in self.data)
        changed, *_ = replay_period(altered, START, START+1)
        for m in ("ridge2", "ols2", "original_choice"):
            self.assertEqual(original[0][m], changed[0][m])

    def test_outcome_and_controlled_cells(self):
        fs, *_ = replay_period(self.data, START, START+1)
        a, old = score(self.data, fs, START, START+1)
        changed = tuple(replace(e, value=700000) if (e.index,e.release)==(START,3)
                        else e for e in self.data)
        b, new = score(changed, fs, START, START+1)
        self.assertNotEqual(a[0]["third_ridge2_k"], b[0]["third_ridge2_k"])
        self.assertEqual(old, new)
        self.assertEqual(a[0]["first_ridge2_k"], b[0]["first_ridge2_k"])
        with self.assertRaises(ValueError):
            score(self.data, fs+fs, START, START+1)
        with self.assertRaises(ValueError):
            score(self.data, [dict(fs[0], month="2013-03")], START, START+1)

    def test_no_revision_null(self):
        first = {e.index: e.value for e in self.data if e.release==1}
        data = tuple(replace(e, value=first[e.index]) for e in self.data)
        fs, *_ = replay_period(data, START, START+1)
        errors, cells = score(data, fs, START, START+1)
        self.assertEqual(errors[0]["gap_k"], 0)
        for r in cells:
            for k in ("training", "input", "interaction", "total"):
                self.assertAlmostEqual(r[f"pred_{k}_k"], 0)
                self.assertAlmostEqual(r[f"loss_{k}_k"], 0)

    def test_loss_interaction_can_come_from_absolute_value(self):
        pred = [-2, -1, 0, 1]
        self.assertEqual(effects(pred)["interaction"], 0)
        self.assertEqual(effects(list(map(abs,pred)))["interaction"], 2)
