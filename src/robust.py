"""TimeLens fixed candidate set and annual selection. No scoring-file access."""
from dataclasses import dataclass

import numpy as np

from audit import require
from models import PENALTY, RULES

SEVEN = RULES + ("mean12", "median12", "huber")
ALL = SEVEN + ("first_mean12", "first_median12")


@dataclass(frozen=True)
class Case:
    name: str
    pool: tuple = SEVEN
    window: int = 24
    bound: bool = False
    average: bool = False


CASES = (Case("seven"), Case("four", RULES),
         *(Case("add_"+m, RULES+(m,)) for m in ALL[4:]),
         Case("bounded", bound=True), Case("average", average=True))
PAYROLL = (Case("four_23", RULES, window=23), Case("four_bound", RULES, bound=True))


def snapshot(values, t):
    """Mask unreleased cells before fitting. Age zero is the first estimate."""
    require(values.ndim == 2 and values.shape[1] == 3 and 12 <= t <= len(values),
            "Invalid release array or decision index")
    observed = values[:t].astype(float, copy=True)
    observed[-1, 1:] = np.nan
    observed[-2, 2] = np.nan
    require(np.isfinite(observed[:, 0]).all() and np.isfinite(observed[:-1, 1]).all()
            and np.isfinite(observed[:-2, 2]).all(), "Missing eligible estimate")
    return observed


def latest(history, indices):
    return history[indices, np.minimum(2, len(history)-1-indices)]


def design(history, t, refresh):
    """Return supervised rows, labels and one probe. Training labels always stop at t-1."""
    require(12 <= t <= len(history), "Prediction outside decision history")
    j = np.arange(2, t+1)
    if refresh:
        x = np.column_stack((latest(history, j-1), latest(history, j-2)))
    else:
        x = np.column_stack((history[j-1, 0], history[j-2, 1]))
    return x[:-1], history[2:t, 0], x[-1]


def robust_scale(y):
    mad = np.median(np.abs(y - np.median(y)))
    s = 1.4826 * mad if mad > 0 else y.std()
    require(s > 0 and np.isfinite(s), "Degenerate Huber scale")
    return s


def huber_fit(z, y, limit=500):
    """IRLS with a fixed threshold, free intercept and unweighted n in the penalty.

    Divide residuals by a fixed training scale for conditioning. Both squared
    loss and slope penalty scale by the same factor. Stop on the gradient of
    the actual convex objective, even when an iterate seems to stop moving.
    """
    s = robust_scale(y)
    center = np.median(y)
    target = (y-center)/s
    a = np.column_stack((np.ones(len(y)), z))
    penalty = np.diag([0., PENALTY, PENALTY])
    weights = np.ones(len(y))
    for _ in range(limit):
        left = a.T * weights / len(y)
        beta = np.linalg.solve(left @ a + penalty, left @ target)
        r = target - a @ beta
        score = (a.T @ np.clip(r, -1.345, 1.345))/len(y) - penalty @ beta
        if np.max(np.abs(score)) <= 1e-11:
            return beta*s + np.array([center, 0., 0.])
        weights = 1.345 / np.maximum(1.345, np.abs(r))
    raise ValueError("Huber fit did not converge")


def candidates(history, t, refresh=False, *, query_history=None):
    """Use the planned timing unless a diagnostic varies the validation inputs separately."""
    x, y, probe = design(history, t, refresh)
    if query_history is None:
        query_history = history if refresh else history[:t]
    else:
        require(t <= len(query_history), "Validation query predates its origin")
        probe = latest(query_history, np.array([t-1, t-2]))
    mu, sd = x.mean(0), x.std(0)
    require(np.all(sd > 0), "Constant predictor")
    z, q = (x-mu)/sd, (probe-mu)/sd
    rhs = z.T @ (y-y.mean())/len(y)
    ridge = np.linalg.solve(z.T @ z/len(y) + PENALTY*np.eye(2), rhs)
    huber = huber_fit(z, y)
    first = history[t-12:t, 0]
    rolling = latest(query_history, np.arange(t-12, t))
    out = np.array([probe[0], probe.mean(), y.mean()+q[0]*rhs[0], y.mean()+q @ ridge,
                    rolling.mean(), np.median(rolling), huber[0]+q @ huber[1:],
                    first.mean(), np.median(first)])
    require(np.isfinite(out).all(), "Non-finite forecast")
    return out


def predictions(values, t, decision=None):
    """A retrospective fit may refresh features to decision, never past it."""
    at = t if decision is None else decision
    require(at >= t, "Decision predates validation origin")
    h = snapshot(values, at)
    return candidates(h, t, decision is not None)


def clipped(pred, y):
    return np.clip(pred, y.min(), y.max())


@dataclass(frozen=True)
class Choice:
    best: str
    second: str
    margin: float
    deletions: tuple

    def deploy(self, pred, average):
        if not average:
            return pred[ALL.index(self.best)]
        return np.mean([pred[ALL.index(m)] for m in self.deletions])


def choose(loss, pool):
    """Restore pool order on ties. Deletions omit scores without refitting."""
    require(loss.shape[1] == len(pool) and len(loss) >= 2 and np.isfinite(loss).all(),
            "Incomplete validation scores")
    scores = loss.mean(0)
    a, b = np.argsort(scores, kind="stable")[:2]
    # Explicit recomputation avoids residuals from subtracting out a large loss.
    omitted = tuple(pool[np.argmin(np.delete(loss, i, axis=0).mean(0))]
                    for i in range(len(loss)))
    return Choice(pool[a], pool[b], scores[b]-scores[a], omitted)


def january(values, t, cases):
    """All validation data cross a common January information boundary."""
    history = snapshot(values, t)
    require(t % 12 == 0 and t >= 36, "Invalid January decision")
    val = []
    for i in range(t-24, t):
        early = candidates(snapshot(history, i), i)
        revised = candidates(history, i, refresh=True)
        val.append([early, revised])
    val = np.asarray(val)  # validation month, policy, model
    bounds = np.array([clipped(v, history[2:i, 0]) for i, v in enumerate(val, t-24)])
    selections = {}
    for case in cases:
        pred = (bounds if case.bound else val)[-case.window:]
        loss = np.abs(pred - history[t-case.window:t, 0, None, None])
        cols = [ALL.index(m) for m in case.pool]
        selections[case.name] = tuple(choose(block[:, cols], case.pool)
                                      for block in loss.transpose(1, 0, 2))
    return selections, val
