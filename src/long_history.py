"""Replay industrial production from 1973 with continuous and restarted training histories."""
from datetime import date
from itertools import combinations

import numpy as np

from audit import ROOT, require, save
from robust import CASES, SEVEN, january, predictions
from study_data import FOLDER, levels, reports, AGES
from study_report import read

ARCHIVE = FOLDER / "history"
OUT = ROOT / "reproduced" / "research" / "history"
BLOCKS = ((1982, 1991), (1992, 2003), (2004, 2012), (2013, 2024))
TABLES = ("periods", "continuous_annual", "restart_annual", "benchmarks", "omissions", "precision")
FIRST = 1973
LAST = 2024
WARMUP = 108


def source(early=ARCHIVE):
    """Append only missing agency rows, joining the original snapshots by key."""
    rows = levels(FOLDER / "g17_levels.txt")
    for line in (early / "early_levels.txt").read_text(encoding="ascii").splitlines():
        prefix, code, suffix = line[:25].strip().strip('"').split(".")
        year = int(line[25:29])
        key = (code, year, AGES.index(prefix))
        require(code == "b50001" and suffix == "s" and 1972 <= year <= 1981 and
                len(line) == 149 and key not in rows, "Invalid or duplicate early level row")
        rows[key] = [float(line[i:i+10]) for i in range(29, 149, 10)]
    require(len(rows) == 436+40, "Incomplete early G.17 levels")
    values = np.array([[rows["b50001", y, a] for a in range(4)]
                       for y in range(1972, LAST+1)]).transpose(0, 2, 1).reshape(-1, 4)
    require(np.isfinite(values).all() and (values > 0).all(), "Invalid index level")
    dates = [date.fromisoformat(r["release_date"]) for r in read(early / "early_dates.csv")]
    require([d.year*12+d.month-1 for d in dates] == list(range(1973*12, 1983*12+1)),
            "Incomplete early publication calendar")
    calendar = [d.isoformat() for d in dates] + list(reports(FOLDER / "g17_dates.csv").values())
    require(len(calendar) == 627, "Unexpected full release count")
    return values[11:], calendar


def growth(x):
    """December 1972 is the first denominator. Both levels share a publication."""
    return 100 * (x[..., 1:, :3] / x[..., :-1, 1:] - 1)


def replay(series, calendar, start, end):
    """Run one expanding history with nine years before its first scored January."""
    offset = (start-FIRST-9)*12
    require(offset >= 0 and start <= end <= LAST, "Invalid historical period")
    v = series[offset:(end-FIRST+1)*12]
    annual, loss = [], []
    for t in range(WARMUP, len(v), 12):
        choices, _ = january(v, t, CASES[:2])
        pred = np.array([predictions(v, j)[:len(SEVEN)] for j in range(t, t+12)])
        truth = v[t:t+12, 0]
        errors = {m: abs(truth - pred[:, j]) for j, m in enumerate(SEVEN)}
        errors["equal_mean"] = abs(truth-pred.mean(1))
        errors["cross_median"] = abs(truth-np.median(pred, axis=1))
        for case in CASES[:2]:
            a, b = [selection.best for selection in choices[case.name]]
            annual.append(dict(train_from=start-9, year=start+(t-WARMUP)//12,
                               decision=calendar[offset+t], pool=len(case.pool),
                               original=a, refreshed=b, original_mae=errors[a].mean(),
                               refreshed_mae=errors[b].mean(), gap=(errors[b]-errors[a]).mean()))
            if case.name == "seven":
                errors.update(original=errors[a], refreshed=errors[b])
        loss.append(errors)
    return annual, {m: np.concatenate([r[m] for r in loss]) for m in loss[0]}


def summarize(annual, first, last, pool, mode):
    records = [r for r in annual if r["pool"] == pool and first <= r["year"] <= last]
    require([r["year"] for r in records] == list(range(first, last+1)), "Missing decision")
    return dict(mode=mode, train_from=records[0]["train_from"], first=first, last=last, pool=pool,
                changes=sum(r["original"] != r["refreshed"] for r in records),
                original=np.mean([r["original_mae"] for r in records]),
                refreshed=np.mean([r["refreshed_mae"] for r in records]),
                gap=np.mean([r["gap"] for r in records]))


def benchmarks(loss):
    rows = [dict(series=r["series"], first=r["start"], last=int(r["start"])+11,
                 unit=r["unit"], method=r["method"], mae=r["mae"],
                 median_absolute=r["median"], worst_absolute=r["worst"])
            for r in read(FOLDER / "diagnostics" / "benchmarks.csv")]
    for m, err in loss.items():
        rows.append(dict(series="Total", first=1982, last=2024, unit="pp", method=m,
                         mae=err.mean(), median_absolute=np.median(err), worst_absolute=err.max()))
    return rows


def omissions(annual):
    gaps = {r["year"]:r["gap"] for r in annual if r["pool"] == 7}
    require(len(gaps) == 43, "Incomplete long replay")
    for size in (1, 2):
        for drop in combinations(gaps, size):
            yield dict(year1=drop[0], year2=drop[1] if size == 2 else "",
                       gap=np.mean([g for y, g in gaps.items() if y not in drop]))


def compute(out=OUT, *, precision=True):
    raw, calendar = source()
    series = growth(raw)
    annual, errors = replay(series, calendar, 1982, 2024)
    periods, restarted = [], []
    for first, last in BLOCKS:
        subset, _ = replay(series, calendar, first, last)
        restarted.extend(subset)
        for n in (7, 4):
            periods.append(summarize(annual, first, last, n, "continuous"))
            periods.append(summarize(subset, first, last, n, "restart"))
    periods.extend(summarize(annual, 1982, 2024, n, "continuous") for n in (7, 4))
    save(out / "periods.csv", periods)
    save(out / "continuous_annual.csv", annual)
    save(out / "restart_annual.csv", restarted)
    save(out / "benchmarks.csv", benchmarks(errors))
    save(out / "omissions.csv", list(omissions(annual)))
    if precision:
        from precision import simulate
        save(out / "precision.csv", simulate(raw, annual))


if __name__ == "__main__":
    compute()
