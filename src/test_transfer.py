"""Second calculation of the primary comparison from the published index rows.

Build growth by report cycle with plain Python, use raw-unit augmented least
squares, and solve Huber by repeated clipping of residuals and least squares.
The production implementation instead solves a reweighted regression.
"""
from statistics import fmean, median, pstdev
import unittest

import numpy as np

from study import replay
from study_data import FOLDER, panels

ORDER = ("persistence", "mean2", "ar1", "ridge2", "mean12", "median12", "huber")


def growth_rates():
    levels = {}
    for line in (FOLDER/"g17_levels.txt").read_text(encoding="ascii").splitlines():
        key, year, *monthly = line.split()
        stage, series, _ = key.strip('"').split(".")
        if series == "b50001":
            age = 0 if stage == "init" else int(stage[-1])
            for i, v in enumerate(monthly):
                month = 12*(int(year)-1983)+i
                levels[month+age+1, month] = float(v)
    # Key by report month, then observation month. Both levels in the
    # ratio must come from the same monthly publication.
    return {(d, m): 100*(levels[d,m]/levels[d,m-1]-1)
            for m in range(252) for d in range(m+1, m+4)}


def independent(rates, t, refresh=None):
    def value(month, at):
        cycle = min(refresh or at, month+3)
        return rates[cycle, month]

    lag = [[1., value(i-1, i), value(i-2, i)] for i in range(2, t+1)]
    x, query = np.array(lag[:-1]), np.array(lag[-1])
    y = np.array([rates[i+1, i] for i in range(2, t)])
    ar = query[:2] @ np.linalg.lstsq(x[:, :2], y, rcond=None)[0]
    penalty = np.diag(x.std(0)*np.sqrt(0.1*len(x)))[1:]
    operator = np.linalg.pinv(np.vstack((x, penalty)))[:, :len(y)]
    ridge = operator @ y
    # At convergence the unweighted Ridge fit to fitted values plus the
    # clipped residual has exactly the Huber first-order conditions.
    d = 1.345*(1.4826*median(abs(y-median(y))) or pstdev(y))
    beta = ridge
    for _ in range(1000):
        fitted = x @ beta
        update = operator @ (fitted + np.clip(y-fitted, -d, d))
        if max(abs(update-beta)) < 1e-12:
            break
        beta = update
    else:
        raise ValueError("Independent Huber check did not converge")
    previous = [value(i, t) for i in range(t-12, t)]
    return np.array([query[1], fmean(query[1:]), ar, query @ ridge,
                     fmean(previous), median(previous), query @ update])


class Transfer(unittest.TestCase):
    def test_all_primary_predictions_and_choices(self):
        a = panels()[0]
        self.assertEqual((a.name, a.start), ("Total", 1983))
        choices, validation, forecasts, _ = replay(a)
        rates = growth_rates()
        expected, observed = [], []
        gaps = []
        for t in range(108, 252, 12):
            winners = []
            for k, refresh in enumerate((None, t)):
                errors = []
                for j in range(t-24, t):
                    pred = independent(rates, j, refresh)
                    row = validation[(t-108)*4+2*(j-t+24)+k]
                    self.assertEqual(row["month"], a.month(j))
                    observed.append([row[m] for m in ORDER])
                    expected.append(pred)
                    errors.append(abs(pred - rates[j+1,j]))
                winners.append(int(np.argmin(np.mean(errors, axis=0))))
            self.assertEqual([ORDER[i] for i in winners], [c.best for c in choices[t]["seven"]])
            for j in range(t, t+12):
                pred = independent(rates, j)
                expected.append(pred)
                observed.append([forecasts[j-108][m] for m in ORDER])
                loss = abs(pred[winners]-rates[j+1,j])
                gaps.append(loss[1]-loss[0])
        self.assertEqual(np.size(observed), 5040)
        np.testing.assert_allclose(observed, expected, atol=1e-8, rtol=0)
        self.assertAlmostEqual(fmean(gaps), -0.007490237284, places=9)
