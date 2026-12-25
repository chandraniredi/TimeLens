"""Check the study-specific calendar and BLS numeric extracts. All values in thousands."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
NY = ZoneInfo("America/New_York")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(filename):
    with (ROOT / "data" / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def month(i):
    return f"{2004 + i // 12:04d}-{i % 12 + 1:02d}"


@dataclass(frozen=True)
class Estimate:
    index: int
    release: int
    published: datetime
    value: int | None
    source: str
    method: str


def check_reports(reports, table):
    """Restricted to this regular calendar. Later periods require a new audit."""
    require(len(reports) == 110 and len(table) == 108, "Unexpected coverage")
    for i, row in enumerate(table):
        require(row["month"] == month(i), f"Order or gap at {month(i)}")
        a, b, c = (int(row[f"{name}_k"]) for name in ("first", "second", "third"))
        for key, expected in (("second_minus_first_k", b-a), ("third_minus_second_k", c-b),
                              ("third_minus_first_k", c-a)):
            require(int(row[key]) == expected, f"{month(i)}: inconsistent {key}")
    ledger = []
    for i, r in enumerate(reports):
        date = r["release_date"]
        dt = datetime.fromisoformat(date+"T08:30:00").replace(tzinfo=NY)
        require(date[:7] == month(i+1), f"Unexpected publication month {date}")
        require(dt.tzname() == r["zone_header"], f"PDF timezone mismatch {date}")
        if i:
            require(reports[i-1]["next_scheduled_date"] == date, f"Schedule mismatch {date}")
        url = dt.strftime("https://www.bls.gov/news.release/archives/empsit_%m%d%Y.pdf")
        require(r["source_pdf"] == url, f"Unexpected source {date}")
        levels = [int(r[k]) for k in ("sa_level_t_k", "sa_level_t_minus_1_k",
                                      "sa_level_t_minus_2_k")]
        page = int(r["b1_page"])
        changes = [levels[0]-levels[1], levels[1]-levels[2]]
        methods = [(page, "B-1 level difference")]*2
        require(changes[0] == int(r["b1_change_t_k"]), f"B-1 change {date}")
        if r["sa_level_t_minus_3_k"]:
            changes.append(levels[2]-int(r["sa_level_t_minus_3_k"]))
            methods.append((page, "B-1 level difference"))
        else:
            summary = [int(r[k]) for k in ("summary_change_t_k", "summary_change_t_minus_1_k",
                                           "summary_change_t_minus_2_k")]
            require(changes == summary[:2], f"Summary B and B-1 disagree {date}")
            changes.append(summary[2])
            methods.append((int(r["summary_b_page"]), "Summary B direct change"))
        for lag, value in enumerate(changes):
            idx = i-lag
            if not 0 <= idx < len(table):
                continue
            key = ("first_k", "second_k", "third_k")[lag]
            require(value == int(table[idx][key]), f"Table mismatch {month(idx)} {key}")
            p, method = methods[lag]
            ledger.append(Estimate(idx, lag+1, dt, value, f"{url}#page={p}", method))
    require(len(set((r.index, r.release) for r in ledger)) == len(ledger) == 324,
            "Missing or duplicate estimate")
    return tuple(ledger)


def load():
    return check_reports(read("reports.csv"), read("revisions.csv"))


def audit_files(out):
    ledger = load()
    save(out / "estimates.csv", [
        dict(month=month(r.index), release=r.release, value_k=r.value,
             embargo_et=r.published.isoformat(),
             embargo_utc=r.published.astimezone(timezone.utc).isoformat(),
             archival_source=r.source, check_method=r.method) for r in ledger])
    return ledger


def cutoff(ledger, target):
    """Decision time is triggered by an actual preceding release, not a future date."""
    anchors = [r for r in ledger if r.index == target-1 and r.release == 1]
    require(len(anchors) == 1, f"Missing or duplicate anchor before {month(target)}")
    return anchors[0].published + timedelta(minutes=30)
