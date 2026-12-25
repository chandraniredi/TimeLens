"""Build the current-month payroll forecasts. This module never reads score tables."""
from hashlib import sha256
from math import isfinite
import numpy as np

from audit import cutoff, month, require
from models import History, RULES, predict, select

ALL = (*RULES, "ols2")


def design(h, t):
    x = np.array([h.features(i, "original") for i in range(2, t+1)], dtype=float)
    y = np.array([h.get(i, 1).value for i in range(2, t)], dtype=float)
    return x, y


def forecast(eligible, t, at):
    """One feasible fit. Reject even an unused future record at this boundary."""
    require(all(e.published <= at for e in eligible), "Future data passed to worker")
    require(at == cutoff(eligible, t) and at.strftime("%Y-%m") == month(t), "Wrong origin")
    h = History(eligible, at)
    require(not any(i >= t for i, _ in h.rows), "Target or later month already visible")
    estimates = predict(h, t)
    x, y = design(h, t)
    # Additional comparator only. OLS with an intercept is invariant to rescaling.
    matrix = np.column_stack((np.ones(len(y)), x[:-1]))
    coef, _, rank, _ = np.linalg.lstsq(matrix, y, rcond=None)
    require(rank == 3, "Rank-deficient OLS")
    estimates["ols2"] = float(np.r_[1, x[-1]] @ coef)
    require(all(isfinite(v) for v in estimates.values()), "Non-finite prediction")
    content = "".join(f"{i},{k},{e.published.isoformat()},{e.value}\n"
                      for (i, k), e in sorted(h.rows.items()))
    return dict(month=month(t), cutoff_et=at.isoformat(), n_train=len(y),
                eligible_sha256=sha256(content.encode()).hexdigest(),
                lag1_k=int(x[-1, 0]), lag2_k=int(x[-1, 1]), **estimates)


def replay_period(ledger, start, stop):
    """Annual choices fixed before each year's forecast stream. No future score join."""
    require(start % 12 == 0 and stop > start, "Start in January")
    forecasts, validation, decisions = [], [], []
    for t in range(start, stop):
        at = cutoff(ledger, t)
        eligible = tuple(e for e in ledger if e.published <= at)
        if t % 12 == 0:
            choices, scores, trace = select(eligible, t)
            validation.extend(trace)
            for m in RULES:
                decisions.append(dict(year=month(t)[:4], model=m,
                                      original_mae_k=scores["original"][m],
                                      refreshed_mae_k=scores["refreshed"][m]))
        forecasts.append(dict(**forecast(eligible, t, at),
                              original_choice=choices["original"],
                              refreshed_choice=choices["refreshed"]))
    return forecasts, validation, decisions
