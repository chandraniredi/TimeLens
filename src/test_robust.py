"""Check eligibility, optimization and deployment using synthetic and archived inputs."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from robust import (ALL, CASES, PAYROLL, choose, clipped, design, huber_fit,
                    january, predictions, robust_scale, snapshot)
from study import payroll_check, replay, score, timing
from study_data import FOLDER, START, levels, panels, reports


class Sources(unittest.TestCase):
    def test_same_cycle_growth(self):
        early, late, *others = panels()
        self.assertEqual((early.start, late.start, len(others)), (1983, 2004, 4))
        raw = levels(FOLDER/"g17_levels.txt")
        for p in (early, late):
            for t in (0, 11, START, 251):
                for age in range(3):
                    def level(i, v):
                        return raw["b50001", p.start+i//12, v][i%12]
                    expected = 100*(level(t, age)/level(t-1, age+1)-1)
                    self.assertAlmostEqual(p.values[t, age], expected)
                    self.assertEqual(p.dates[t+age+1][:7], p.month(t+age+1))
        self.assertEqual(late.dates[START+9], "2013-10-28")
        self.assertEqual(early.dates[START], "1992-01-17")

    def test_input_damage(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"input"
            rows = (FOLDER/"g17_levels.txt").read_text().splitlines()
            for bad in (rows[1:], rows+[rows[0]], [rows[0][:29]+"    0.0000"+rows[0][39:]]+rows[1:]):
                path.write_text("\n".join(bad))
                with self.assertRaises(ValueError):
                    levels(path)
            cal = (FOLDER/"g17_dates.csv").read_text().splitlines()
            path.write_text("\n".join(cal[:88]+cal[89:]))
            with self.assertRaises(ValueError):
                reports(path)


class Estimation(unittest.TestCase):
    def test_huber_unpenalized_intercept_and_gradient(self):
        # Reconstruct first-order conditions directly in raw response units.
        t = np.arange(1., 61.)
        x = np.column_stack((np.sin(t), np.cos(t/7)))
        z = (x-x.mean(0))/x.std(0)
        y = 2*x[:, 0]+0.1*t
        y[-1] = 10000.
        beta = huber_fit(z, y)
        d = 1.345*1.4826*np.median(abs(y-np.median(y)))
        influence = np.clip(y-beta[0]-z@beta[1:], -d, d)
        self.assertAlmostEqual(influence.mean(), 0., places=8)
        np.testing.assert_allclose(z.T@influence/len(y), .1*beta[1:], atol=1e-9)
        np.testing.assert_allclose(huber_fit(z, 10*y+20), 10*beta+[20,0,0], atol=1e-9)
        self.assertAlmostEqual(robust_scale(np.array([1.,1.,4.])), np.sqrt(2))
        with self.assertRaises(ValueError):
            robust_scale(np.ones(5))
        with self.assertRaisesRegex(ValueError, "converge"):
            huber_fit(z, y, limit=1)

    def test_future_mutation_truncation_and_positive_control(self):
        a = panels()[-1].values
        t = 192
        i, k = np.indices(a.shape)
        b = np.where(i+k >= t, 999999., a)
        c = np.where(i+k >= t, np.nan, a)[:t]
        expected = predictions(a, t)
        cases = CASES + PAYROLL
        base, trace = january(a, t, cases)
        for altered in (b, c):
            np.testing.assert_array_equal(predictions(altered, t), expected)
            choices, other = january(altered, t, cases)
            np.testing.assert_array_equal(other, trace)
            self.assertEqual(choices, base)
        b[t-1, 0] += 55
        self.assertEqual(predictions(b,t)[0]-expected[0], 55)
        b[t-2, 1] = np.nan
        with self.assertRaisesRegex(ValueError, "eligible"):
            january(b, t, cases)

    def test_refresh_and_label_cutoff(self):
        a = panels()[-1].values
        h = snapshot(a, 192)
        x, y, q = design(h, 190, True)
        np.testing.assert_array_equal(y, a[2:190, 0])
        np.testing.assert_array_equal(q, [a[189, 2], a[188, 2]])
        self.assertEqual(x[-1, 0], a[188, 2])
        r = predictions(a, 190, 192)
        self.assertAlmostEqual(r[4], a[178:190, 2].mean())
        self.assertAlmostEqual(r[5], np.median(a[178:190, 2]))
        np.testing.assert_array_equal(r[-2:], predictions(a, 190)[-2:])
        with self.assertRaises(ValueError):
            predictions(a, 190, 189)


class Decisions(unittest.TestCase):
    def test_order_and_averaging(self):
        pool = ("mean2", "persistence")
        c = choose(np.array([[0., 2.], [1., 0.], [1., 0.]]), pool)
        self.assertEqual((c.best, c.margin), ("mean2", 0.))
        self.assertEqual(c.deletions, ("persistence", "mean2", "mean2"))
        pred = np.arange(len(ALL))*3
        self.assertEqual(c.deploy(pred, True), 2)
        self.assertEqual(c.deploy(pred, False), 3)
        np.testing.assert_array_equal(clipped([-2, 1, 2], np.array([0., 1.])), [0, 1, 1])

    def test_payroll_reconstruction(self):
        p = panels()[-1]
        c, trace, fs, deployed = replay(p)
        payroll_check(trace, fs, c)
        summary, annual, models = score(p, c, fs, deployed)
        self.assertEqual((len(annual), len(models)), (132, 18))
        full = {r["case"]: r for r in summary if r["sample"] == "all"}
        self.assertEqual([full[n]["disagree"] for n in
                         ("four", "add_first_median12", "add_median12")], [6, 1, 3])
        self.assertAlmostEqual(full["four"]["gap"], 622.79970533)
        self.assertAlmostEqual(full["four_bound"]["gap"], 23.07443477)
        for pair in c.values():
            self.assertEqual(pair["seven"], pair["average"])
        with self.assertRaises(ValueError):
            score(p, c, fs, deployed[:-1])
        r = [s for s in timing(p) if not s["bounded"]]
        self.assertAlmostEqual(np.mean([s["future_minus_available"] for s in r]), 76.9059407)
