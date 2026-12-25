"""Post hoc investigation of a large error. No replacement model or rescore of the protocol."""
from statistics import fmean

import numpy as np

from audit import cutoff
from models import History, PENALTY
from operational import design


def influence(ledger, forecasts, errors, cells, start):
    """Remove the newest training loss term, holding scaler and n*lambda fixed.

    In an intercept-augmented design, the exact rank-one update isolates
    how the newest label contributes to the prediction on the current input.
    """
    rows = []
    ridge = {r["month"]: r for r in cells if r["model"] == "ridge2"}
    deltas = [ridge[f["month"]]["loss_total_k"] for f in forecasts]
    for i, (f, error) in enumerate(zip(forecasts, errors, strict=True)):
        t = start+i
        x, y = design(History(ledger, cutoff(ledger, t)), t)
        z = (x-x[:-1].mean(0))/x[:-1].std(0)
        a = np.column_stack((np.ones(len(z)), z))
        old, last, query = a[:-2], a[-2], a[-1]
        gram = old.T @ old + np.diag([0, len(y)*PENALTY, len(y)*PENALTY])
        theta = np.linalg.solve(gram, old.T @ y[:-1])
        direction = np.linalg.solve(gram, last)
        gain = (query @ direction)/(1+last @ direction)
        residual = y[-1]-last @ theta
        base = query @ theta
        update = gain*residual
        np.testing.assert_allclose(base+update, f["ridge2"], rtol=0, atol=1e-8)
        rows.append(dict(month=f["month"], prior_fit_k=float(base),
                         latest_residual_k=float(residual), gain=float(gain),
                         latest_update_k=float(update), ridge_k=f["ridge2"],
                         gap_without_month_k=fmean(e["gap_k"] for e in errors if e is not error),
                         ridge_delta_without_month_k=fmean(deltas[:i]+deltas[i+1:])))
    return rows
