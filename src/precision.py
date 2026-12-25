"""Rounding stress test for continuous total production. No extra dependencies."""
import numpy as np

from audit import require
from long_history import WARMUP, growth
from models import PENALTY
from robust import SEVEN, huber_fit

SEED = 20261219
DRAWS = 512
EARLY = 19*12  # December 1972 denominator through December 1991 inclusive


def mask_for(levels):
    mask = (np.arange(len(levels))[:, None] <= EARLY) & (levels == levels.round(1))
    mask[0, 0] = False  # Unused initial estimate of December 1972.
    return mask


def regressors(x, y, query):
    """Batched centered Ridge and Huber. Penalize the two standardized slopes only."""
    mu = x.mean(1, keepdims=True)
    sd = x.std(1, keepdims=True)
    require((sd > 0).all(), "Constant simulated predictor")
    z = (x-mu)/sd
    q = (query-mu[:, 0])/sd[:, 0]
    design = np.concatenate([np.ones((*y.shape, 1)), z], axis=2)
    transposed = design.swapaxes(1, 2)
    forecast_row = np.column_stack([np.ones(len(q)), q])
    penalty = np.diag([0., PENALTY, PENALTY])*y.shape[1]
    coef = np.linalg.solve(transposed @ design + penalty, transposed @ y[..., None])
    ridge = (forecast_row * coef[..., 0]).sum(1)
    ar = y.mean(1) + q[:, 0]*(z[:, :, 0]*y).mean(1)

    median = np.median(y, axis=1, keepdims=True)
    scale = 1.4826*np.median(abs(y-median), axis=1)
    scale = np.where(scale > 0, scale, y.std(1))
    require((scale > 0).all(), "Degenerate simulated Huber scale")
    bound = 1.345 * scale[:, None, None]
    # Newton steps on the active residuals. Use the ordinary TimeLens solver
    # for any unresolved batch members. Never accept a nonconverged iterate.
    for _ in range(12):
        residual = y[..., None]-design @ coef
        score = transposed @ np.clip(residual, -bound, bound) - penalty @ coef
        finished = np.max(abs(score), axis=(1, 2)) <= 1e-11*scale*y.shape[1]
        if finished.all():
            break
        active = abs(residual) < bound
        hessian = transposed @ (active*design) + penalty
        hessian[:, 0, 0] = np.maximum(hessian[:, 0, 0], 1)
        coef += np.linalg.solve(hessian, score)
    else:
        for j in range(len(y)):
            coef[j, :, 0] = huber_fit(z[j], y[j])
    return ar, ridge, (forecast_row*coef[..., 0]).sum(1)


def predict_batch(v, t, decision=None):
    """One origin for a batch of histories. Annual refresh never changes label dates."""
    d = t if decision is None else decision
    require(12 <= t <= d <= v.shape[1], "Bad simulated cutoff")
    i = np.arange(2, t)
    if decision is None:
        x = np.stack([v[:, i-1, 0], v[:, i-2, 1]], axis=-1)
    else:
        x = np.stack([v[:, i-k, np.minimum(2, d-1-i+k)] for k in (1, 2)], axis=-1)
    lags = np.arange(t-1, t-13, -1)
    recent = v[:, lags, np.minimum(d-1-lags, 2)]
    pair = recent[:, :2]
    ar, ridge, huber = regressors(x, v[:, 2:t, 0], pair)
    result = np.column_stack([pair[:, 0], pair.mean(1), ar, ridge, recent.mean(1),
                              np.median(recent, axis=1), huber])
    require(np.isfinite(result).all(), "Invalid simulated forecast")
    return result


def batch(v, reference):
    """Rank by each simulation's validation labels, then score the same two choices twice."""
    n, length, _ = v.shape
    start = WARMUP-24
    original = np.stack([predict_batch(v, t) for t in range(start, length)], axis=1)
    # With three releases, all predictor cells for t are mature at t+2.
    # Cache only fully mature predictions reused in overlapping windows.
    mature = {}
    winners, simulated, archived = [], [], []
    for d in range(WARMUP, length, 12):
        updated = []
        for t in range(d-24, d):
            if t+2 > d:
                updated.append(predict_batch(v, t, d))
            else:
                if t not in mature:
                    mature[t] = predict_batch(v, t, t+2)
                updated.append(mature[t])
        past = original[:, d-24-start:d-start]
        val = np.stack([past, np.stack(updated, axis=1)], axis=2)
        losses = abs(val-v[:, d-24:d, 0, None, None]).mean(axis=1)
        choice = losses.argmin(axis=-1)
        winners.append(choice)
        future = original[:, d-start:d+12-start]
        pair = np.take_along_axis(future, choice[:, None, :], axis=2)
        for target, output in ((v[:, d:d+12, 0], simulated),
                               (reference[None, d:d+12, 0], archived)):
            err = abs(pair-target[..., None])
            output.append((err[:, :, 1]-err[:, :, 0]).mean(axis=1))
    return tuple(np.stack(x, axis=1) for x in (winners, simulated, archived))


def simulate(raw, annual, draws=DRAWS, size=64):
    mask = mask_for(raw)
    require(mask.sum() == 887, "Unexpected number of early levels on one-decimal grid")
    base = {r["year"]:(r["original"], r["refreshed"]) for r in annual if r["pool"] == 7}
    reference = growth(raw)
    rng = np.random.default_rng(SEED)
    records = []
    for first in range(0, draws, size):
        shape = (min(size, draws-first), *raw.shape)
        values = growth(raw + rng.uniform(-0.05, 0.05, shape)*mask)
        require((values[:, EARLY:] == reference[EARLY:]).all(), "Changed a later growth rate")
        for w, sim, fixed in zip(*batch(values, reference), strict=True):
            row = dict(draw=len(records)+1, changes=int((w[:, 0] != w[:, 1]).sum()),
                       synthetic_gap=sim.mean(), fixed_score_gap=fixed.mean())
            for year in (1991, 2000):
                j = year-1982
                a, b = [SEVEN[k] for k in w[j]]
                row[f"original_{year}"] = a
                row[f"refreshed_{year}"] = b
                row[f"same_pair_{year}"] = int((a, b) == base[year])
                row[f"fixed_score_gap_{year}"] = fixed[j]
            records.append(row)
        if draws >= size:
            print(f"Checked {len(records)}/{draws} rounding histories", flush=True)
    return records
