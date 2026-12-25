"""Exploratory fixed-model revision stress test, 2010–2012 only."""
import numpy as np
from audit import ROOT, load, month, cutoff, save
from models import History, PENALTY, replay
from vintages import mean_absolute_difference as mad


def compare():
    data = load()
    outcomes = {(e.index, e.release): e.value for e in data}
    rows = []
    for t in range(72, 108):
        h = History(data, cutoff(data, t))
        x = np.array([h.features(i, "original") for i in range(2, t)], dtype=float)
        y = np.array([h.get(i, 1).value for i in range(2, t)])
        mu, sd = x.mean(axis=0), x.std(axis=0)
        z = (x - mu) / sd
        original = h.features(t, "original")
        # Later values are used solely for retrospective sensitivity.
        revised = (outcomes[t-1, 3], outcomes[t-2, 3])
        probes = (np.array([original, revised]) - mu) / sd
        for method, penalty in [('ols2', 0.0), ('ridge2', PENALTY)]:
            w = np.linalg.solve(z.T @ z + len(y)*penalty*np.eye(2), z.T @ (y-y.mean()))
            live, stressed = y.mean() + probes @ w
            if method == 'ridge2':
                np.testing.assert_allclose(live, replay(data,t)['ridge2'], atol=1e-9, rtol=0)
            rows.append(dict(month=month(t), model=method, first_k=outcomes[t,1],
                             forecast_k=float(live), stress_only_k=float(stressed)))
    return rows


if __name__ == '__main__':
    rows = compare()
    save(ROOT/'analysis'/'matched.csv', rows)
    for name in ('ols2','ridge2'):
        block = [r for r in rows if r['model']==name]
        f = [r['forecast_k'] for r in block]
        print(name, 'MAE', mad(f,[r['first_k'] for r in block]),
              'mean absolute shift', mad(f,[r['stress_only_k'] for r in block]))
