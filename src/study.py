"""Replay the model selection study and record each forecast before scoring."""
import csv
from collections import Counter

import numpy as np

from audit import ROOT, require, save
from models import PENALTY, POLICIES, RULES
from reference import refit
from robust import ALL, CASES, PAYROLL, clipped, design, january, predictions, snapshot
from study_data import N, START, panels


def tag(panel):
    return dict(series=panel.name, start=panel.start+9, unit=panel.unit)


def replay(panel):
    """Produce all forward predictions before computing realized comparisons."""
    a = panel.values
    require(a.shape == (N, 3) and len(panel.dates) == N+3, "Incomplete data")
    cases = CASES + (PAYROLL if panel.name == "Payroll" else ())
    choices, trace, forward, selected = {}, [], [], []
    for t in range(START, N):
        if t % 12 == 0:
            decisions, val = january(a, t, cases)
            choices[t] = decisions
            for i, pair in enumerate(val, t-24):
                for p, pred in zip(POLICIES, pair):
                    trace.append(dict(decision=panel.dates[t], month=panel.month(i),
                                      policy=p, **dict(zip(ALL, pred))))
        pred = predictions(a, t)
        forward.append(dict(month=panel.month(t), origin=panel.dates[t], **dict(zip(ALL, pred))))
        bounded = clipped(pred, a[2:t, 0])
        for case in cases:
            pair = decisions[case.name]
            deployed = [choice.deploy(bounded if case.bound else pred, case.average)
                        for choice in pair]
            selected.append(dict(month=panel.month(t), case=case.name,
                                 original=deployed[0], refreshed=deployed[1]))
    return choices, trace, forward, selected


def describe(errors):
    return dict(mae=errors.mean(), median=np.median(errors), worst=errors.max())


def summary(errors, choices):
    out = dict(n=len(errors), years=len(choices),
               disagree=sum(c[0].best != c[1].best for c in choices))
    for i, p in enumerate(POLICIES):
        out.update({p+"_"+k: v for k, v in describe(errors[:, i]).items()})
    out["gap"] = (errors[:, 1]-errors[:, 0]).mean()
    return out


def score(panel, choices, forward, selected):
    y = panel.values[START:, 0]
    months = [panel.month(t) for t in range(START, N)]
    require([r["month"] for r in forward] == months, "Forward alignment error")
    summary_rows, annual, models = [], [], []
    cases = list(choices[START])
    require(len(selected) == len(cases)*len(y), "Missing forecasts")
    for name in cases:
        rows = [r for r in selected if r["case"] == name]
        require([r["month"] for r in rows] == months, "Case alignment error")
        pred = np.array([[r[p] for p in POLICIES] for r in rows])
        loss = np.abs(pred-y[:, None])
        decisions = [choices[t][name] for t in range(START, N, 12)]
        for j, pair in enumerate(decisions):
            t = START+j*12
            row = dict(**tag(panel), case=name, year=panel.start+t//12, decision=panel.dates[t])
            for k, (p, c) in enumerate(zip(POLICIES, pair)):
                counts = Counter(c.deletions)
                row.update({p: c.best, p+"_second": c.second, p+"_margin": c.margin,
                            p+"_changes": len(c.deletions)-counts[c.best],
                            p+"_votes": " ".join(f"{m}={counts[m]}" for m in ALL if counts[m]),
                            p+"_mae": loss[j*12:j*12+12, k].mean()})
            row["gap"] = row["refreshed_mae"] - row["original_mae"]
            annual.append(row)
        summary_rows.append(dict(**tag(panel), case=name, sample="all", **summary(loss, decisions)))
        if panel.name == "Payroll":
            keep = [i for i in range(12) if panel.start+9+i != 2020]
            restricted = loss.reshape(12, 12, 2)[keep].reshape(-1, 2)
            summary_rows.append(dict(**tag(panel), case=name, sample="without_2020",
                                     **summary(restricted, [decisions[i] for i in keep])))
    for model in ALL:
        errors = np.abs(np.array([f[model] for f in forward])-y)
        models.append(dict(**tag(panel), model=model, sample="all", **describe(errors)))
        if panel.name == "Payroll":
            keep = [m[:4] != "2020" for m in months]
            models.append(dict(**tag(panel), model=model, sample="without_2020",
                               **describe(errors[keep])))
    return summary_rows, annual, models


def payroll_check(trace, forward, selections):
    """Compare forecasts and annual choices with the date-based payroll implementation."""
    def table(name):
        with (ROOT/"extension"/(name+".csv")).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    for j, (row, old) in enumerate(zip(forward, table("forecasts"), strict=True)):
        require((row["month"], row["origin"]) == (old["month"], old["cutoff_et"]),
                "Wrong payroll forecast time")
        pair = selections[START+j//12*12]["four"]
        require([c.best for c in pair] == [old[p+"_choice"] for p in POLICIES],
                "Wrong payroll winner")
        for m in RULES:
            require(abs(row[m]-float(old[m])) < 1e-8, "Payroll forecast mismatch")
    lookup = {(r["decision"], r["month"], r["policy"]): r for r in trace}
    for old in table("validation"):
        for p in POLICIES:
            row = lookup[old["selection_cutoff"], old["validation_month"], p]
            require(abs(row[old["model"]]-float(old[p+"_k"])) < 1e-8, "Validation mismatch")


def timing(panel):
    """Retrospective only. Keep the probe fixed and allow one extra future field."""
    require(panel.name == "Payroll", "Timing diagnostic is specific to the payroll ledger")
    a = panel.values
    out = []
    for t in range(START, N):
        h = snapshot(a, t)
        frozen, y, q = design(h, t, False)
        live, _, query = design(h, t, True)
        require(np.array_equal(query, q), "Probe changed")
        future = np.column_stack((a[1:t-1, 2], a[:t-2, 2]))
        check = future.copy()
        check[-1, 0] = a[t-2, 1]
        require(np.array_equal(live, check), "Expected one unavailable training cell")
        raw = np.array([refit(x, y, q, PENALTY, frozen) for x in (frozen, live, future)])
        for bound, pred in ((False, raw), (True, clipped(raw, y))):
            loss = np.abs(pred-a[t, 0])
            out.append(dict(month=panel.month(t), bounded=bound, first=a[t, 0],
                            **dict(zip(("frozen", "available", "future"), pred)),
                            available_minus_frozen=loss[1]-loss[0],
                            future_minus_available=loss[2]-loss[1]))
    return out


def compute(out, studies=None):
    stats, decisions, models = [], [], []
    for panel in (panels() if studies is None else studies):
        folder = out/f"{panel.name.lower()}_{panel.start+9}"
        choices, trace, forward, selected = replay(panel)
        save(folder/"forecasts.csv", forward)
        save(folder/"validation.csv", trace)
        save(folder/"deployed.csv", selected)
        if panel.name == "Payroll":
            payroll_check(trace, forward, choices)
            save(out/"timing.csv", timing(panel))
        s, d, m = score(panel, choices, forward, selected)
        stats.extend(s)
        decisions.extend(d)
        models.extend(m)
        save(folder/"releases.csv", [dict(month=panel.month(i), estimate=j+1,
             available=panel.dates[i+j+1], value=value)
             for i, row in enumerate(panel.values) for j, value in enumerate(row)])
        print(panel.name, panel.start+9, "seven-rule MAE gap", format(s[0]["gap"], "+.6f"), panel.unit)
    save(out/"summary.csv", stats)
    save(out/"decisions.csv", decisions)
    save(out/"standalone.csv", models)


if __name__ == "__main__":
    compute(ROOT/"reproduced"/"research")
