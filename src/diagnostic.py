"""Retrospective experiments. Neither target labels nor revised probes enter A."""
from math import isclose, isfinite
from statistics import fmean

import numpy as np

from audit import cutoff, month, require
from models import History, PENALTY
from operational import ALL, design

PAIRED = ("ridge2", "ols2")
ARMS = "BDEC"


def effects(values):
    b, d, e, c = values
    result = dict(training=e-b, input=d-b, interaction=c-d-e+b, total=c-b)
    require(all(isfinite(x) for x in result.values()) and
            isclose(sum(list(result.values())[:3]), c-b, abs_tol=1e-8),
            "Contrast identity failed")
    return result


def fitted(x, y, center, scale, penalty):
    # The scaler stays fixed, but centering the transformed columns here
    # profiles out a NEW, unpenalized intercept for each training arm.
    z = (x-center)/scale
    z = z-z.mean(axis=0)
    w = np.linalg.solve(z.T @ z/len(y) + penalty*np.eye(2), z.T @ (y-y.mean())/len(y))
    beta = w/scale
    return np.r_[y.mean()-x.mean(axis=0) @ beta, beta]


def controlled(ledger, t, forecast, values):
    h = History(ledger, cutoff(ledger, t))
    x, y = design(h, t)
    revised = np.array([[values[i-1, 3], values[i-2, 3]] for i in range(2, t+1)], float)
    mu, sd = x[:-1].mean(axis=0), x[:-1].std(axis=0)
    probes = np.column_stack((np.ones(2), np.vstack((x[-1], revised[-1]))))
    for model, penalty in zip(PAIRED, (PENALTY, 0.0)):
        before, after = (fitted(m[:-1], y, mu, sd, penalty) for m in (x, revised))
        pred = np.r_[probes @ before, probes @ after].tolist()
        require(isclose(pred[0], forecast[model], abs_tol=1e-8, rel_tol=0), "A and B disagree")
        loss = [abs(p-values[t, 1]) for p in pred]
        contrib = (revised[-1]-x[-1])*before[1:]
        require(isclose(sum(contrib), pred[1]-pred[0], abs_tol=1e-8), "Input attribution")
        row = dict(month=month(t), model=model,
                   revised_lag1_k=int(revised[-1, 0]), revised_lag2_k=int(revised[-1, 1]),
                   lag1_effect_k=float(contrib[0]), lag2_effect_k=float(contrib[1]))
        for tag, fit in (("original", before), ("revised", after)):
            row.update({f"{tag}_{k}": float(v) for k, v in zip(("intercept", "beta1", "beta2"), fit)})
        for label, data in (("pred", pred), ("loss", loss)):
            row.update({f"{label}_{k}_k": v for k, v in zip(ARMS, data)})
            row.update({f"{label}_{k}_k": v for k, v in effects(data).items()})
        yield row


def score(ledger, forecasts, start, stop):
    require([r["month"] for r in forecasts] == [month(t) for t in range(start, stop)],
            "Forecast identities are missing, duplicated or misaligned")
    values = {(e.index, e.release): e.value for e in ledger}
    require(len(values) == len(ledger), "Duplicate outcome")
    errors, cells = [], []
    for t, f in enumerate(forecasts, start):
        at = cutoff(ledger, t)
        require(f["cutoff_et"] == at.isoformat(), "Wrong forecast date")
        row = dict(month=f["month"])
        for k, name in ((1, "first"), (3, "third")):
            target = values[t, k]
            require(isfinite(target), "Non-finite outcome")
            row[name+"_k"] = target
            for m in ALL:
                row[f"{name}_{m}_k"] = abs(f[m]-target)
        u, v = (row["first_"+f[p+"_choice"]+"_k"] for p in ("original", "refreshed"))
        row.update(original_k=u, refreshed_k=v, gap_k=v-u)
        differences = [row[f"{p}_persistence_k"]-row[f"{p}_mean2_k"] for p in ("first", "third")]
        row["comparison"] = ("tie" if 0 in differences else
                             "reversal" if differences[0]*differences[1] < 0 else "same")
        errors.append(row)
        cells.extend(controlled(ledger, t, f, values))
    return errors, cells


def summarize(forecasts, errors, cells):
    annual, omissions, stats, contrasts = [], [], [], []
    years = sorted({r["month"][:4] for r in forecasts})
    by_id = {(r["month"], r["model"]): r for r in cells}

    def avg(block, key):
        return fmean(r[key] for r in block)

    for year in years:
        f = [r for r in forecasts if r["month"][:4] == year]
        batch = [r for r in errors if r["month"][:4] == year]
        require(len(batch) == len(f) == 12, "Incomplete year")
        choices = {(r["original_choice"], r["refreshed_choice"]) for r in f}
        require(len(choices) == 1, "Choice changed midyear")
        a, b = choices.pop()
        ridge = [by_id[r["month"], "ridge2"] for r in batch]
        annual.append(dict(year=year, original_choice=a, refreshed_choice=b,
                           original_mae_k=avg(batch,"original_k"), refreshed_mae_k=avg(batch,"refreshed_k"),
                           gap_k=avg(batch,"gap_k"), ridge_delta_k=avg(ridge,"loss_total_k"),
                           reversals=sum(r["comparison"]=="reversal" for r in batch)))
        kept = [r for r in errors if r["month"][:4] != year]
        omissions.append(dict(omit=year, n=len(kept), gap_k=avg(kept, "gap_k"),
                              ridge_delta_k=avg([by_id[r["month"], "ridge2"] for r in kept], "loss_total_k")))
    for cohort in ("all", "without_2020"):
        block = [r for r in errors if cohort == "all" or not r["month"].startswith("2020")]
        for m in ALL:
            stats.append(dict(cohort=cohort, model=m, n=len(block),
                              first_mae_k=avg(block, f"first_{m}_k"),
                              third_mae_k=avg(block, f"third_{m}_k")))
        for m in PAIRED:
            matched = [by_id[r["month"], m] for r in block]
            metrics = {k: avg(matched, k) for k in matched[0] if k.startswith(("loss_", "pred_"))}
            contrasts.append(dict(cohort=cohort, model=m, n=len(block),
                                  abs_shift_k=fmean(abs(r["pred_input_k"]) for r in matched),
                                  lower=sum(r["loss_total_k"] < 0 for r in matched),
                                  higher=sum(r["loss_total_k"] > 0 for r in matched), **metrics))
    return dict(annual=annual, omissions=omissions, metrics=stats, contrasts=contrasts)
