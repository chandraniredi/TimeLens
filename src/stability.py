"""Exploratory stability checks on two existing G.17 histories. No new holdout."""
from itertools import combinations

import numpy as np

from audit import ROOT, require, save
from long_history import growth, source
from revision_study import Replay
from robust import SEVEN
from study_data import START

ARCHIVE = ROOT / "research" / "stability"
OUT = ROOT / "reproduced" / "research" / "stability"
TABLES = ("schedules", "january", "pools", "omissions", "trace", "benchmarks", "yearly")
POLICIES = (("frozen", "origin"), ("updated", "updated"))


def decide(scores, pool):
    """Use the original tie order even when only a subset is eligible."""
    ids = np.array(pool)
    return ids[np.argmin(scores[..., ids], axis=-1)]


def pooled(annual, choices):
    # Each selected forecast stream has 12 targets per year.
    return np.take_along_axis(annual, choices, axis=1)


def one_deletion(losses, annual, first_year):
    """Delete one validation score in one January. All other scores and fits stay fixed."""
    require(losses.shape == (len(annual), 24, 2, 7), "Unexpected validation shape")
    base = losses.mean(1).argmin(-1)
    fixed = pooled(annual, base)
    for j, block in enumerate(losses):
        year = first_year+j
        for k in range(24):
            pair = np.delete(block, k, axis=0).mean(0).argmin(-1)
            trial = fixed.copy()
            trial[j] = annual[j, pair]
            yield dict(year=year, omitted=f"{year-2+k//12}-{1+k%12:02d}",
                       original=SEVEN[pair[0]], refreshed=SEVEN[pair[1]],
                       changed_original=int(pair[0]!=base[j, 0]),
                       changed_refreshed=int(pair[1]!=base[j, 1]),
                       original_mae=trial[:, 0].mean(), refreshed_mae=trial[:, 1].mean(),
                       gap=(trial[:, 1]-trial[:, 0]).mean())


def benchmark_years(years, annual, winners):
    """January, 24 months, seven rules. Remove a scoring year without refitting."""
    selected = pooled(annual, winners)
    losses = np.column_stack((selected, annual[:, SEVEN.index("huber")]))
    for j, year in enumerate(years):
        original, refreshed, huber = losses[j]
        a, b, h = np.delete(losses, j, axis=0).mean(0)
        yield dict(year=year, original=SEVEN[winners[j, 0]], refreshed=SEVEN[winners[j, 1]],
                   original_mae=original, refreshed_mae=refreshed, huber_mae=huber,
                   original_without=a, refreshed_without=b, huber_without=h,
                   original_minus_huber_without=a-h, refreshed_minus_huber_without=b-h,
                   refreshed_minus_original_without=b-a)


def panel(values, first, tables):
    end = len(values)
    require(end % 12 == 0 and first in (1982, 1992), "Unexpected scoring panel")
    targets = np.arange(START, end)
    years = first+np.arange(len(targets)//12)
    replay = Replay(values)
    labels = values[targets, 0]
    forecasts = np.stack([replay.predict(t, t, "frozen", "origin") for t in targets])
    errors = abs(forecasts-labels[:, None])
    annual = errors.reshape(len(years), 12, 7).mean(1)
    expanding = np.array([np.median(values[2:t, 0]) for t in targets])
    tables["benchmarks"].append(dict(first=first, targets=len(labels), huber=errors[:, -1].mean(),
                                    expanding_median=abs(expanding-labels).mean()))
    for anchor in range(1, 13):
        # Map each target to the most recent decision. Keep partial edge years.
        decision, index = np.unique(targets-(targets-anchor+1)%12, return_inverse=True)
        index = index.ravel()
        block = np.array([[replay.errors(d, 36, *p) for p in POLICIES]
                          for d in decision]).transpose(0, 2, 1, 3)
        for width in range(12, 37):
            scores = block[:, -width:].mean(1)
            record = dict(first=first, anchor=anchor, width=width, locks=len(decision))
            choices = {}
            for n in (4, 7):
                winners = choices[n] = decide(scores, range(n))
                forward = np.take_along_axis(errors, winners[index], axis=1)
                delta = forward[:, 1]-forward[:, 0]
                record[f"original{n}"] = forward[:, 0].mean()
                record[f"refreshed{n}"] = forward[:, 1].mean()
                record[f"gap{n}"] = delta.mean()
                record[f"differ{n}"] = int((winners[:, 0]!=winners[:, 1]).sum())
                keep = ~np.isin(np.repeat(years, 12), [2000] if first == 1992 else [1991, 2000])
                record[f"omitted{n}"] = delta[keep].mean()
            tables["schedules"].append(record)
            if anchor != 1:
                continue
            for j, year in enumerate(years):
                tables["january"].append(dict(first=first, width=width, year=year,
                    original4=SEVEN[choices[4][j, 0]], refreshed4=SEVEN[choices[4][j, 1]],
                    original7=SEVEN[choices[7][j, 0]], refreshed7=SEVEN[choices[7][j, 1]]))
            if width != 24:
                continue
            for size in range(4):
                for extra in combinations(range(4, 7), size):
                    winners = decide(scores, (*range(4), *extra))
                    forward = pooled(annual, winners)
                    tables["pools"].append(dict(first=first,
                        added="+".join(SEVEN[i] for i in extra) or "none",
                        switches=int((winners[:, 0]!=winners[:, 1]).sum()),
                        original_mae=forward[:, 0].mean(), refreshed_mae=forward[:, 1].mean(),
                        gap=(forward[:, 1]-forward[:, 0]).mean()))
            if first == 1982:
                tables["yearly"].extend(benchmark_years(years, annual, choices[7]))
            if first == 1992:
                tables["omissions"].extend(one_deletion(block[:, -24:], annual, first))
                j = 2000-first
                for i, rule in enumerate(SEVEN):
                    part = block[j, -24:, :, i]
                    tables["trace"].append(dict(rule=rule, original24=scores[j, 0, i],
                        refreshed24=scores[j, 1, i], original23=part[1:, 0].mean(),
                        refreshed23=part[1:, 1].mean(), refreshed_jan1998=part[0, 1],
                        forward2000=annual[j, i]))
    replay.cached.cache_clear()


def compute(out=OUT):
    series = growth(source()[0])
    tables = {name: [] for name in TABLES}
    panel(series[120:372], 1992, tables)  # Fresh 1983 start through December 2003
    panel(series, 1982, tables)           # Continuous from 1973 through December 2024
    for name, rows in tables.items():
        save(out/(name+".csv"), rows)


if __name__ == "__main__":
    compute()
