"""Second solution using table columns and augmented least squares, no replay imports.

Only applicable after the regular monthly report order has passed the archive audit.
"""
import csv
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1] / "data"
ORDER = ("persistence", "mean2", "ar1", "ridge2", "ols2")


def table_data():
    rows = []
    for name in ("revisions.csv", "extension_revisions.csv"):
        with (BASE / name).open(encoding="utf-8", newline="") as f:
            rows.extend(csv.DictReader(f))
    return np.array([[float(r[k+"_k"]) for k in ("first", "second", "third")] for r in rows])


def refit(train, y, probes, penalty, scale_from):
    center, scale = scale_from.mean(0), scale_from.std(0)
    z = (train-center)/scale
    # Explicit intercept and two artificial penalty observations.
    matrix = np.column_stack((np.ones(len(train)), z))
    aug = np.column_stack((np.zeros(2), np.eye(2)*np.sqrt(penalty*len(y))))
    coef = np.linalg.lstsq(np.vstack((matrix, aug)), np.r_[y, 0., 0.], rcond=None)[0]
    return coef[0] + ((probes-center)/scale) @ coef[1:]


def features(a, t, refresh=None):
    i = np.arange(2, t+1)
    cols = []
    for lag in (1, 2):
        j = i-lag
        version = lag if refresh is None else np.minimum(refresh-j, 3)
        cols.append(a[j, version-1])
    return np.column_stack(cols)


def predictions(a, t, refresh=None):
    x = features(a, t, refresh)
    y = a[2:t, 0]
    intercept, slope = np.linalg.lstsq(np.c_[np.ones(len(y)), x[:-1, 0]], y, rcond=None)[0]
    return np.array([x[-1, 0], x[-1].mean(), intercept+slope*x[-1, 0],
                     *(refit(x[:-1], y, x[-1], p, x[:-1]) for p in (0.1, 0.0))])


def crosscheck(forecasts, traces, cells):
    values = table_data()
    validate = {(r["selection_cutoff"][:4], r["validation_month"], r["model"]): r for r in traces}
    paired = {(r["month"], r["model"]): r for r in cells}
    residuals = []
    if (len(forecasts), len(validate), len(paired)) != (144, 1152, 288):
        raise ValueError("Unexpected reference dimensions")
    for t, f in enumerate(forecasts, 108):
        date = f"{2004+t//12}-{t%12+1:02d}"
        if f["month"] != date:
            raise ValueError("Unexpected month")
        residuals.extend(predictions(values, t)-[f[m] for m in ORDER])
        if t % 12 == 0:
            choices = []
            for policy, as_of in (("original", None), ("refreshed", t)):
                stack = []
                for j in range(t-24, t):
                    key = f"{2004+j//12}-{j%12+1:02d}"
                    row = predictions(values, j, as_of)[:4]
                    observed = [validate[date[:4], key, m][policy+"_k"] for m in ORDER[:4]]
                    residuals.extend(row-observed)
                    stack.append(row)
                losses = np.abs(np.array(stack)-values[t-24:t, :1]).mean(axis=0)
                choices.append(ORDER[np.argmin(losses)])
        if choices != [f["original_choice"], f["refreshed_choice"]]:
            raise ValueError("Choice mismatch")
        x = features(values, t)
        revised = features(values, t, t+3)
        probes = np.stack((x[-1], revised[-1]))
        for name, strength in (("ridge2", 0.1), ("ols2", 0.0)):
            fit = paired[date, name]
            result = np.concatenate([refit(a[:-1], values[2:t, 0], probes, strength, x[:-1])
                                     for a in (x, revised)])
            residuals.extend(result-[fit[f"pred_{v}_k"] for v in "BDEC"])
    np.testing.assert_allclose(residuals, 0.0, rtol=0, atol=1e-8)
    return len(residuals), float(max(abs(x) for x in residuals))
