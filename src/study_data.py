"""Construct release-ordered histories after checking actual publication order."""
import csv
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

from audit import ROOT, cutoff, require
from extended_audit import archive

FOLDER = ROOT / "research"
CODES = {"b50001": "Total", "b00004": "Manufacturing", "g21": "Mining",
         "g2211a2": "Utilities"}
AGES = ("init", "rev1", "rev2", "rev3")
YEARS = 21
N = 12 * YEARS
START = 9 * 12


@dataclass(frozen=True)
class Panel:
    name: str
    start: int
    unit: str
    values: np.ndarray  # [reference month, age 0/1/2]
    dates: tuple        # report introducing the previous month, indexed by origin

    def month(self, t):
        return f"{self.start+t//12:04d}-{t%12+1:02d}"


def levels(path):
    """Parse the published 25+4+12*10 fixed-width annual level records."""
    expected = {(code, year, age) for code in CODES
                for year in range(1982 if code == "b50001" else 2003, 2025)
                for age in range(4)}
    rows = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key = line[:25].strip().strip('"').lower().split(".")
        if len(key) != 3 or key[0] not in AGES or key[1] not in CODES or key[2] != "s":
            continue
        k = key[1], int(line[25:29]), AGES.index(key[0])
        if k not in expected:
            continue
        require(k not in rows and len(line.rstrip()) == 149, f"Duplicate or malformed {k}")
        rows[k] = [float(line[i:i+10]) for i in range(29, 149, 10)]
        require(all(np.isfinite(x) and x > 0 for x in rows[k]), f"Invalid levels {k}")
    require(set(rows) == expected, f"Incomplete G.17 levels {sorted(expected-set(rows))[:3]}")
    return rows


def reports(path):
    with path.open(encoding="ascii", newline="") as f:
        dates = [date.fromisoformat(r["release_date"]) for r in csv.DictReader(f)]
    expected = list(range(1983*12+1, 2025*12+3))
    require([d.year*12+d.month-1 for d in dates] == expected, "G.17 release month gap")
    return dict(zip(expected, (d.isoformat() for d in dates)))


def production(rows, calendar, code, start):
    # Form within-report growth rates. Each column uses the next older
    # observation at ONE GREATER revision age in the denominator.
    data = np.array([[rows[code, y, a] for a in range(4)]
                     for y in range(start-1, start+YEARS)]).transpose(0, 2, 1).reshape(-1, 4)
    growth = 100 * (data[12:, :3] / data[11:-1, 1:] - 1)
    dates = ("",) + tuple(calendar[start*12+t] for t in range(1, N+3))
    return Panel(CODES[code], start, "pp", growth, dates)


def payroll():
    data = archive()
    records = {(e.index, e.release): e for e in data}
    dates = ("",) + tuple(cutoff(data, t).isoformat() for t in range(1, N+1))
    # The two remaining reports only supply revisions of the final targets.
    dates += tuple(records[N-1, r].published.isoformat() for r in (2, 3))
    for (i, r), e in records.items():
        anchor = records[min(i+r-1, N-1), max(1, i+r-N+1)]
        require(e.published == anchor.published, f"Unexpected payroll cycle {i} {r}")
    values = np.array([[records[i, r].value for r in (1, 2, 3)] for i in range(N)], float)
    return Panel("Payroll", 2004, "k jobs", values, dates)


def panels():
    rows = levels(FOLDER / "g17_levels.txt")
    calendar = reports(FOLDER / "g17_dates.csv")
    return [production(rows, calendar, "b50001", 1983),
            *(production(rows, calendar, code, 2004) for code in CODES), payroll()]


if __name__ == "__main__":
    if len(sys.argv) == 2:
        require(levels(Path(sys.argv[1])) == levels(FOLDER / "g17_levels.txt"),
                "Downloaded values differ from the G.17 snapshot")
    for p in panels():
        print(p.name, p.start, p.values.shape, p.dates[START], p.dates[-1])
