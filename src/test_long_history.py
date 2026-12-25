"""Long replay checks, including a comparison of the two regression solvers."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from history_report import ARCHIVE, check, read
from long_history import source, growth
from precision import mask_for, predict_batch
from robust import predictions
from study_data import panels


class LongHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.dates = source()
        cls.series = growth(cls.raw)
        cls.annual = read(ARCHIVE / "continuous_annual.csv")

    def test_join_and_previous_histories(self):
        check()
        self.assertEqual(self.raw.shape, (625, 4))
        self.assertEqual(self.dates[120][:7], "1983-01")
        self.assertEqual(self.dates[121][:7], "1983-02")
        for panel in panels()[:2]:
            self.assertEqual(panel.name, "Total")
            begin = (panel.start-1973)*12
            np.testing.assert_array_equal(self.series[begin:begin+252], panel.values)

    def test_missing_source_and_calendar_fail(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("early_dates.csv", "early_levels.txt"):
                (folder/name).write_bytes((ARCHIVE/name).read_bytes())
            for name in ("early_dates.csv", "early_levels.txt"):
                file = folder/name
                data = file.read_bytes()
                file.write_bytes(data + data.splitlines(keepends=True)[-1])
                with self.assertRaises(ValueError):
                    source(folder)
                file.write_bytes(data)

    def test_selections_and_omissions(self):
        for pool in ("4", "7"):
            rows = [r for r in self.annual if r["pool"] == pool]
            self.assertEqual([int(r["year"]) for r in rows], list(range(1982,2025)))
            for r in rows:
                self.assertEqual(r["decision"], self.dates[(int(r["year"])-1973)*12])
                self.assertAlmostEqual(float(r["refreshed_mae"])-float(r["original_mae"]),float(r["gap"]))
                if r["refreshed"] == r["original"]:
                    self.assertEqual(float(r["gap"]),0)
        gaps = {r["year"]:float(r["gap"]) for r in rows}
        self.assertEqual(sum(v != 0 for v in gaps.values()),11)
        self.assertAlmostEqual(sum(gaps.values())/43, -0.00747158469298)
        omitted = read(ARCHIVE / "omissions.csv")
        self.assertEqual(len(omitted),946)
        for r in omitted:
            remaining = [v for y, v in gaps.items() if y not in (r["year1"],r["year2"])]
            self.assertAlmostEqual(sum(remaining)/len(remaining), float(r["gap"]))
        self.assertEqual([(r["year1"],r["year2"]) for r in omitted if float(r["gap"]) > 0],
                         [("1991","2000")])

    def test_restarts_recover_all_planned_total_decisions(self):
        planned = {(r["year"], {"seven":"7", "four":"4"}[r["case"]]):r
                   for r in read(ARCHIVE.parent/"decisions.csv")
                   if r["series"]=="Total" and r["case"] in ("four","seven")}
        checked = 0
        for r in read(ARCHIVE / "restart_annual.csv"):
            key = r["year"],r["pool"]
            if key in planned:
                for k in ("original","refreshed"):
                    self.assertEqual(r[k],planned[key][k])
                self.assertAlmostEqual(float(r["gap"]),float(planned[key]["gap"]))
                checked += 1
        self.assertEqual(checked,48)

    def test_simulated_predictors_respect_each_boundary(self):
        rng = np.random.default_rng(20261219)
        v = growth(self.raw + rng.uniform(-.05,.05,(3,*self.raw.shape))*mask_for(self.raw))
        self.assertEqual(mask_for(self.raw).sum(),887)
        self.assertTrue((v[:,228:] == self.series[228:]).all())
        i, age = np.indices(self.series.shape)
        for t in (84, 107, 216, 324, 612):
            for d in (None, t+1, t+2):
                result = predict_batch(v, t, d)
                direct = [predictions(x,t,d)[:7] for x in v]
                np.testing.assert_allclose(result, direct, atol=1e-8, rtol=0)
                later = np.where(i+age >= (d or t), 1e9, v)
                np.testing.assert_array_equal(predict_batch(later,t,d),result)

    def test_precision_draws(self):
        records = read(ARCHIVE/"precision.csv")
        self.assertEqual([int(r["draw"]) for r in records], list(range(1,513)))
        self.assertEqual(sum(int(r["same_pair_1991"]) for r in records),416)
        self.assertEqual(sum(int(r["same_pair_2000"]) for r in records),512)
        for key in ("fixed_score_gap","synthetic_gap"):
            self.assertTrue(all(float(r[key]) < 0 for r in records))


if __name__ == "__main__":
    unittest.main()
