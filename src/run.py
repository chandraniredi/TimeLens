"""Run from the project root with python src/run.py. Uses the included extracts offline."""
import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import fmean

from audit import ROOT, audit_files, cutoff, month, save, require
from models import History, RULES, POLICIES, select, replay

STARTS = (72, 84, 96)  # Jan 2010, Jan 2011, Jan 2012 relative to Jan 2004


def run(out):
    records = audit_files(out)
    print(len(records), "matched estimates from 110 PDFs", dict(Counter(e.method for e in records)))
    forecasts = []
    choices, validations, ranks = [], [], []
    for start in STARTS:
        selected, scores, trace = select(records, start)
        validations.extend(trace)
        date = cutoff(records, start)
        for name in RULES:
            shifts = [v["abs_shift_k"] for v in trace if v["model"] == name]
            ranks.append(dict(year=month(start)[:4], selection_cutoff=date.isoformat(),
                              model=name, validation_months=len(shifts),
                              original_mae_k=scores["original"][name],
                              refreshed_mae_k=scores["refreshed"][name],
                              mean_abs_prediction_shift_k=fmean(shifts),
                              original_chosen=name == selected["original"],
                              refreshed_chosen=name == selected["refreshed"]))
        for i in range(start, start+12):
            point = cutoff(records, i)
            f = replay(records, i)
            h = History(records, point)
            x1, x2 = h.features(i, "original")
            forecasts.append(dict(month=month(i), cutoff_et=point.isoformat(),
                                  lag1_first_k=x1, lag2_second_k=x2, n_training=i-2,
                                  original_choice=selected["original"],
                                  refreshed_choice=selected["refreshed"], **f))
    require(len(forecasts) == 36, "Missing forecast")
    save(out/"forecasts.csv", forecasts)
    save(out/"validation.csv", validations)
    save(out/"selection.csv", ranks)
    # Outcomes only join after the forecast ledger is produced.
    outcomes = {month(e.index): e for e in records if e.release == 1}
    by_year = []
    monthly = []
    for row in forecasts:
        y = outcomes[row["month"]]
        require(y.published > datetime.fromisoformat(row["cutoff_et"]), "Expected a later target")
        errors = {m: abs(y.value-row[m]) for m in RULES}
        monthly.append(dict(month=row["month"], first_k=y.value, **errors,
                            original_error_k=errors[row["original_choice"]],
                            refreshed_error_k=errors[row["refreshed_choice"]]))
    save(out/"errors.csv", monthly)
    for start in STARTS:
        year = month(start)[:4]
        block = [r for r in monthly if r["month"].startswith(year)]
        require(len(block)==12, "Annual score incomplete")
        first = next(r for r in forecasts if r["month"].startswith(year))
        mae = {m: fmean(r[m] for r in block) for m in RULES}
        original, revised = [first[p+"_choice"] for p in POLICIES]
        by_year.append(dict(year=year, **mae, original_choice=original, refreshed_choice=revised,
                            original_mae_k=mae[original], refreshed_mae_k=mae[revised],
                            gap_k=mae[revised]-mae[original]))
    save(out/"annual.csv", by_year)
    for r in by_year:
        print(r)
    base = min(RULES, key=by_year[-1].get)
    check = []
    for drop in monthly[-12:]:
        mae = {m: fmean(row[m] for row in monthly[-12:] if row["month"]!=drop["month"]) for m in RULES}
        leader = min(RULES, key=mae.get)
        check.append(dict(omitted_month=drop["month"], **mae, leader=leader, changed=leader!=base))
    save(out/"sensitivity_2012.csv", check)
    print("2012 leader",base,"changed by excluding", [r['omitted_month'] for r in check if r['changed']])
    # Additional diagnostic suggested by the observed 2010 gap. No new model fits.
    gaps = []
    for year in ("2010","2011","2012"):
        group = [r for r in monthly if r["month"][:4] == year]
        for r in group:
            others = [x["refreshed_error_k"]-x["original_error_k"] for x in group if x!=r]
            gaps.append(dict(month=r["month"], monthly_gap_k=r["refreshed_error_k"]-r["original_error_k"],
                             year_gap_excluding_month_k=fmean(others)))
    save(out/"selection_sensitivity.csv", gaps)
    # Matched development-only distribution and separate within-period comparison.
    values = {(e.index, e.release):e.value for e in records}
    changes = []
    for i in range(108):
        a,b,c = [values[i,k] for k in (1,2,3)]
        changes.append(dict(month=month(i), first_k=a, third_k=c,
                            revision_k=c-a, absolute_revision_k=abs(c-a)))
    save(out/"revisions.csv", changes)
    print("First-to-third mean absolute revision",fmean(r["absolute_revision_k"] for r in changes))
    print("All-month mean signed gap",fmean(r["gap_k"] for r in by_year))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    run(parser.parse_args().out)
