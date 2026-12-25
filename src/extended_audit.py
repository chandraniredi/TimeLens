"""Reconcile the extended calendar without weakening the pilot checks."""
from datetime import datetime
from audit import Estimate, NY, check_reports, month, read, require

START, STOP = 108, 252  # 2013-01 through 2024-12
CORRECTED = "2020-05-08"
BOUND = datetime(2020, 5, 12, 8, 30, tzinfo=NY)
RESCHEDULE = ("2013-10-04", "2013-10-22")
COLUMNS = ("first_k", "second_k", "third_k")


def reconcile(pilot, reports, table):
    """The last two pilot reports already contain three extension values."""
    require(len(pilot) == 110 and len(reports) == len(table) == STOP-START,
            "Unexpected archive length")
    for i, r in enumerate(table, START):
        require(r["month"] == month(i), "Missing month or table reordered")
        a, b, c = (int(r[k]) for k in COLUMNS)
        for k, v in (("second_minus_first_k", b-a), ("third_minus_second_k", c-b),
                     ("third_minus_first_k", c-a)):
            # Preserve one documented discrepancy in a *derived* HTML field.
            # The three printed estimates must still match the archived PDFs.
            if r["month"] == "2023-09" and k == "third_minus_second_k":
                require((a, b, c, int(r[k]), v) == (336, 297, 262, -34, -35),
                        "Unrecognized September 2023 discrepancy")
            else:
                require(int(r[k]) == v, f"Revision identity failed for {month(i)}")
    extension = []
    prior = pilot[START-1]
    for i, r in enumerate(pilot[START:] + reports, START):
        date = r["release_date"]
        published = datetime.fromisoformat(date+"T08:30:00").replace(tzinfo=NY)
        url = published.strftime("https://www.bls.gov/news.release/archives/empsit_%m%d%Y.pdf")
        require(date[:7] == month(i+1) and r["source_pdf"] == url, f"Source/date {date}")
        require(r["zone_header"] in ("ET", published.tzname()), f"Time zone {date}")
        if i >= START + 2:
            require(r["newest_month"] == month(i), f"Report identity {date}")
        planned = prior["next_scheduled_date"]
        require((planned, date) == RESCHEDULE if date == RESCHEDULE[1] else planned == date,
                f"Unaccounted schedule change {date}")
        prior = r
        page = int(r["summary_b_page"])
        require(page > 0, "Missing Summary B page")
        available = BOUND if date == CORRECTED else published
        for lag, field in enumerate(("t", "t_minus_1", "t_minus_2")):
            j = i-lag
            if START <= j < STOP:
                v = int(r[f"summary_change_{field}_k"])
                require(v == int(table[j-START][COLUMNS[lag]]),
                        f"Archive conflict {month(j)} release {lag+1}")
                extension.append(Estimate(j, lag+1, available, v, f"{url}#page={page}",
                                          "Summary B corrected" if date == CORRECTED else "Summary B"))
    keys = {(e.index, e.release) for e in extension}
    require(len(keys) == len(extension) == 3*(STOP-START), "Incomplete extension")
    return tuple(extension)


def archive():
    pilot = read("reports.csv")
    base = check_reports(pilot, read("revisions.csv"))
    extra = reconcile(pilot, read("extension_reports.csv"), read("extension_revisions.csv"))
    return base + extra


def lineage(ledger):
    return [dict(month=month(e.index), release=e.release, value_k=e.value,
                 available_by_et=e.published.isoformat(), source=e.source, method=e.method)
            for e in ledger]
