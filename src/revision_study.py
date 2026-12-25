"""Isolate training and validation revisions while keeping the primary comparison fixed."""
from functools import lru_cache

import numpy as np

from audit import ROOT, require, save
from robust import SEVEN, candidates, snapshot
from study import describe, tag
from study_data import N, START, panels

JANUARIES = range(START, N, 12)
OUT = ROOT/"reproduced"/"research"/"diagnostics"
TABLES = ("mechanisms", "choices", "benchmarks", "calendar", "local", "observations")


class Replay:
    """Memoize identical fits within a single history. All indexes are zero-based."""

    def __init__(self, values):
        self.values = values
        # Only the first three releases matter. By i+1 the newest predictor
        # in a fit through i-1 (month i-2) has its third estimate. At i+2
        # the latest predictor in the query (month i-1) does as well.
        self.cached = lru_cache(maxsize=None)(self._predict)

    def _predict(self, i, train_at, query_at, refresh):
        train = snapshot(self.values, train_at)
        query = snapshot(self.values, query_at)
        return candidates(train, i, refresh=refresh,
                          query_history=query)[:len(SEVEN)]

    def predict(self, i, d, training, inputs):
        require(i <= d <= len(self.values), "Decision window outside available data")
        require(training in ("frozen", "updated", "monthly") and inputs in ("origin", "label", "updated"),
                "Unknown validation policy")
        train_at = min(i+1, d) if training == "updated" else i
        query_at = min(d, i+{"origin": 0, "label": 1, "updated": 2}[inputs])
        return self.cached(i, train_at, query_at, training != "frozen")

    def operational(self, training="frozen"):
        return np.array([self.predict(t, t, training, "origin") for t in range(START, N)])

    def errors(self, d, width, training, inputs):
        require(d-width >= 12, "Insufficient training history")
        pred = np.array([self.predict(i, d, training, inputs) for i in range(d-width, d)])
        return np.abs(pred-self.values[d-width:d, :1])

    def validation(self, training, inputs):
        return np.array([self.errors(d, 24, training, inputs) for d in JANUARIES])


def select(losses):
    return np.argmin(losses.mean(axis=1), axis=1)


def realized(pred, labels, choices):
    ids = np.repeat(choices, 12)
    require(len(ids) == len(pred) == len(labels) == N-START, "Wrong annual lock")
    return np.abs(pred[np.arange(len(ids)), ids] - labels)


def policies(panel, replay):
    """Cross two training histories with three query clocks. Also replay monthly updates."""
    y = panel.values[START:, 0]
    deploy = replay.operational()
    base = select(replay.validation("frozen", "origin"))
    original = realized(deploy, y, base)
    summary, annual = [], []
    performance = {"original": original}
    variants = [("original", "frozen", "origin"), ("training", "updated", "origin"),
                ("inputs", "frozen", "updated"), ("joint", "updated", "updated"),
                ("label", "frozen", "label"), ("training_label", "updated", "label"),
                ("monthly", "monthly", "origin")]
    for name, training, inputs in variants:
        losses = replay.validation(training, inputs)
        winners = select(losses)
        common = realized(deploy, y, winners)
        errors = realized(replay.operational("monthly"), y, winners) if name == "monthly" else common
        if name == "joint":
            performance["refreshed"] = errors
        diff = errors-original
        changed = np.repeat(winners != base, 12)
        record = dict(**tag(panel), policy=name, training=training, inputs=inputs,
                      deploy="monthly" if name == "monthly" else "frozen",
                      switches=int((winners != base).sum()), **describe(errors),
                      gap=diff.mean(), fixed_deploy_gap=(common-original).mean(),
                      switch_months=int(changed.sum()), wins=int((diff < 0).sum()),
                      losses=int((diff > 0).sum()), ties=int((diff == 0).sum()),
                      conditional_gap=diff[changed].mean() if changed.any() else "")
        summary.append(record)
        for j, (best, row) in enumerate(zip(winners, losses)):
            scores = row.mean(0)
            second = np.argsort(scores, kind="stable")[1]
            block = slice(j*12, j*12+12)
            annual.append(dict(**tag(panel), policy=name, year=panel.start+9+j,
                               original=SEVEN[base[j]], selected=SEVEN[best],
                               runner_up=SEVEN[second], margin=scores[second]-scores[best],
                               validation=scores[best], mae=errors[block].mean(),
                               gap=diff[block].mean()))
    fixed = {m: deploy[:, k] for k, m in enumerate(SEVEN)}
    fixed.update(equal_mean=deploy.mean(1), cross_median=np.median(deploy, axis=1),
                 expanding_mean=np.array([panel.values[2:t,0].mean() for t in range(START,N)]))
    performance.update({m: abs(v-y) for m, v in fixed.items()})
    benchmarks = [dict(**tag(panel), method=m, **describe(e),
                       minus_original=(e-original).mean(),
                       minus_refreshed=(e-performance["refreshed"]).mean())
                  for m, e in performance.items()]
    return summary, annual, benchmarks


def calendar(replay):
    """Keep all 144 targets. Non-January decisions have partial edge locks."""
    op = replay.operational()
    y = replay.values[START:,0]
    rows = []
    for anchor in range(1, 13):
        first = START - ((1-anchor) % 12)
        decisions = list(range(first, N, 12))
        # Width only changes which validation scores enter the average.
        losses = np.array([[replay.errors(d, 36, *policy) for policy in
                            (("frozen", "origin"), ("updated", "updated"))]
                           for d in decisions])
        for width in range(12, 37):
            winners = losses[:, :, -width:].mean(axis=2).argmin(axis=2)
            ids = np.repeat(winners, 12, axis=0)[START-first:N-first]
            require(len(ids) == N-START, "Calendar lost targets")
            pred = np.take_along_axis(op, ids, axis=1)
            loss = abs(pred-y[:, None])
            rows.append(dict(window=width, anchor=anchor, locks=len(decisions),
                             disagree=int((winners[:,0] != winners[:,1]).sum()),
                             affected=int((ids[:,0] != ids[:,1]).sum()),
                             original_mae=loss[:,0].mean(), refreshed_mae=loss[:,1].mean(),
                             gap=(loss[:,1]-loss[:,0]).mean()))
    return sorted(rows, key=lambda r: (r["window"], r["anchor"]))


def evaluate_pair(losses, op, labels):
    winners = np.array([select(x) for x in losses])
    errors = np.array([realized(op, labels, w) for w in winners])
    return winners, errors.mean(axis=1), (errors[1]-errors[0]).mean()


def influence(panel, replay):
    """Mask a single use, then one entire growth revision, always restoring the baseline."""
    a = panel.values
    y = a[START:,0]
    op = replay.operational()
    losses = np.stack([replay.validation("frozen", "origin"),
                       replay.validation("updated", "updated")])
    base, _, gap = evaluate_pair(losses, op, y)
    local, whole = [], []
    observations = set()
    for k, d in enumerate(JANUARIES):
        for i in range(d-24, d-1):
            m = i-1
            observations.add(m)
            # A query capped at the target release differs only at lag one.
            trial = losses.copy()
            pred = replay.predict(i, d, "updated", "label")
            trial[1,k,i-d+24] = abs(pred-a[i,0])
            w, _, delta = evaluate_pair(trial, op, y)
            local.append(dict(decision=panel.month(d), query=panel.month(i),
                              observation=panel.month(m), winner=SEVEN[w[1,k]],
                              gap_pp=delta, sign_change=int(delta*gap < 0)))

    flagged = {r["observation"] for r in local if r["sign_change"]}
    for m in sorted(observations):
        masked = a.copy()
        masked[m,2] = masked[m,1]
        alt = Replay(masked)
        trial = losses.copy()
        altered = op.copy()
        # Before m+3 the third estimate cannot enter a decision. Frozen rows
        # never use age two. Only trailing summaries in [m+3,m+12] can change
        # in deployment or original validation. Refreshed fits may change
        # indefinitely, so rerun all eligible downstream validation forecasts.
        for j in range(max(START,m+3), min(N,m+13)):
            altered[j-START] = alt.predict(j, j, "frozen", "origin")
        for k, d in enumerate(JANUARIES):
            if d < m+3:
                continue
            for i in range(max(d-24,m+1), d):
                trial[1,k,i-d+24] = abs(alt.predict(i,d,"updated","updated")-a[i,0])
                if m+3 <= i <= m+12:
                    trial[0,k,i-d+24] = abs(alt.predict(i,d,"frozen","origin")-a[i,0])
        w, _, fixed = evaluate_pair(trial, op, y)
        _, maes, delta = evaluate_pair(trial, altered, y)
        changes = [f"{panel.month(JANUARIES[j])} {('original','refreshed')[pol]} "
                   f"{SEVEN[base[pol,j]]} to {SEVEN[w[pol,j]]}"
                   for j, pol in np.argwhere(w.T != base.T)]
        whole.append(dict(observation=panel.month(m), second_pp=a[m,1], third_pp=a[m,2],
                          flagged_local=int(panel.month(m) in flagged),
                          changed_choices=" | ".join(changes) or "none",
                          fixed_deployment_gap_pp=fixed, fixed_deployment_sign_change=int(fixed*gap < 0),
                          rerun_original_mae_pp=maes[0], rerun_refreshed_mae_pp=maes[1],
                          rerun_gap_pp=delta, rerun_sign_change=int(delta*gap < 0)))
        alt.cached.cache_clear()
    return local, whole


def compute(out=OUT):
    tables = {k: [] for k in TABLES}
    for panel in panels():
        engine = Replay(panel.values)
        for k, rows in zip(TABLES[:3], policies(panel, engine), strict=True):
            tables[k].extend(rows)
        if (panel.name, panel.start) == ("Total", 1983):
            tables["calendar"] = calendar(engine)
            tables["local"], tables["observations"] = influence(panel, engine)
    for k, rows in tables.items():
        save(out/(k+".csv"), rows)
    print("Diagnostics:", ", ".join(f"{len(v)} {k}" for k,v in tables.items()))


if __name__ == "__main__":
    compute()
