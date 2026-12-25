"""Small rolling study. The prediction functions have no scoring-file dependency."""
from __future__ import annotations

from math import sqrt, isfinite
from statistics import fmean
from vintages import latest_known
from audit import cutoff, month, require

RULES = ("persistence", "mean2", "ar1", "ridge2")
POLICIES = ("original", "refreshed")
PENALTY = 0.1


class History:
    """Use only records delivered by one decision time, limited to releases 1–3."""
    def __init__(self, records, at):
        require(at.utcoffset() is not None, "Naive cutoff")
        self.at = at
        self.rows = {}
        by_month = {}
        for e in records:
            if e.published > at:
                continue
            k = (e.index, e.release)
            require(k not in self.rows, f"Duplicate {k}")
            self.rows[k] = e
            dates = by_month.setdefault(e.index, {})
            require(e.published not in dates, f"Duplicate timestamp for {month(e.index)}")
            dates[e.published] = e
        self.latest = {i: latest_known(dates.items(), at) for i, dates in by_month.items()}

    def get(self, i, release):
        e = self.rows.get((i, release)) if release else self.latest.get(i)
        require(e is not None and e.value is not None and isfinite(e.value),
                f"Unavailable {month(i)} release {release}")
        return e

    def features(self, target, policy):
        require(policy in POLICIES, "Unknown information policy")
        a, b = self.get(target-1, 1), self.get(target-2, 2)
        require(a.published == b.published, f"Lags from different reports for {month(target)}")
        if policy == "refreshed":
            a, b = self.get(target-1, None), self.get(target-2, None)
        return a.value, b.value


def predict(history, t, policy="original"):
    # Features frozen at each original cutoff or refreshed by the selection date.
    # In both cases, only labels that existed by the historical fit may be used.
    here = history.get(t-1, 1).published
    x1, x2 = history.features(t, policy)
    pairs = []
    for i in range(2, t):
        y = history.get(i, 1)
        require(y.published <= here, f"Premature label {month(i)}")
        pairs.append((*history.features(i, policy), y.value))
    require(len(pairs) >= 2, "Insufficient training rows")
    a, b, y = zip(*pairs)
    ma, mb, my = map(fmean, (a, b, y))
    u = [v-ma for v in a]
    v = [w-mb for w in b]
    h = [w-my for w in y]

    def moment(p, q):
        return fmean(x*z for x, z in zip(p, q))

    sa, sb = sqrt(moment(u, u)), sqrt(moment(v, v))
    require(sa > 0 and sb > 0, "Constant lag")
    ar = my + moment(u, h) / moment(u, u) * (x1-ma)
    # Solve the standardized 2 x 2 Ridge normal equations for mean squared loss.
    # The fitted intercept centers y. Standardized features each have variance 1.
    cross, d = moment(u, v) / (sa*sb), 1 + PENALTY
    r, s = moment(u, h) / sa, moment(v, h) / sb
    det = d*d - cross*cross
    w1, w2 = (d*r - cross*s)/det, (d*s - cross*r)/det
    ridge = my + w1 * (x1-ma)/sa + w2 * (x2-mb)/sb
    return dict(zip(RULES, (x1, (x1+x2)/2, ar, ridge)))


def replay(records, t):
    at = cutoff(records, t)
    h = History(records, at)
    require((t, 1) not in h.rows, "Target already released")
    return predict(h, t)


def select(records, start):
    """Output two model IDs and the full validation trace, with first releases fixed."""
    at = cutoff(records, start)
    decision = History(records, at)
    require((start, 1) not in decision.rows, "Selection too late")
    traces, losses = [], {p: {m: [] for m in RULES} for p in POLICIES}
    for i in range(start-24, start):
        y = decision.get(i, 1)
        original = replay(records, i)
        refreshed = predict(decision, i, "refreshed")
        for m in RULES:
            for p, f in zip(POLICIES, (original, refreshed)):
                losses[p][m].append(abs(f[m]-y.value))
            traces.append(dict(selection_cutoff=at.isoformat(), validation_month=month(i),
                               model=m, first_k=y.value, original_k=original[m],
                               refreshed_k=refreshed[m], abs_shift_k=abs(original[m]-refreshed[m])))
    scores = {p: {m: fmean(losses[p][m]) for m in RULES} for p in POLICIES}
    winners = {p: min(RULES, key=scores[p].get) for p in POLICIES}
    return winners, scores, traces
