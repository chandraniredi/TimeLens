"""Generate the long-replay report from the checked references."""

from audit import ROOT, require
from integrity import file_hash, manifest_text
from long_history import ARCHIVE, TABLES, OUT
from revision_report import NAMES
from study_report import read, table


def report(folder):
    def rows(name):
        return read(folder / (name+".csv"))

    periods = rows("periods")
    annual = [r for r in rows("continuous_annual") if r["pool"] == "7"]
    omissions = rows("omissions")
    draws = rows("precision")
    gaps = [float(r["gap"]) for r in annual]
    share = 100*sum(gaps[:22])/sum(gaps)
    sections = ["# The 43-year replay in numbers",
                "Exploratory US industrial production results. Error gaps are refreshed minus "
                "original mean absolute error (MAE) in percentage points of monthly growth. "
                "Negative values favor refreshing. [Methods and interpretation](README.md).",
                "## Training history and candidate pool",
                "Each row shows annual disagreements and the error gap. Restarted histories begin "
                "nine years before the first scored January. Continuous fits start in 1973. "
                "The 1992–2003 restart with seven rules is the original primary comparison.",
                table(["Years", "Fit", "Start", "Rules", "Differ", "Original", "Refreshed", "Gap"],
                      [[r["first"]+"–"+r["last"], r["mode"], r["train_from"], r["pool"], r["changes"],
                        *[f"{float(r[k]):.5f}" for k in ("original", "refreshed")],
                        f"{float(r['gap']):+.5f}"] for r in periods]),
                "## Annual differences with seven candidates",
                f"From 1982 through 2003 the signed gaps account for **{share:.1f}%** of the net "
                "improvement. All years have 12 targets. A year with identical choices contributes "
                "zero. The original study and this longer replay share targets.",
                table(["Year", "Original", "Refreshed", "Original MAE", "Refreshed MAE", "Gap"],
                      [[r["year"], NAMES[r["original"]], NAMES[r["refreshed"]],
                        *[f"{float(r[k]):.5f}" for k in ("original_mae", "refreshed_mae")],
                        f"{float(r['gap']):+.5f}"] for r in annual if r["original"] != r["refreshed"]])]
    singles = [r for r in omissions if not r["year2"]]
    pairs = [r for r in omissions if r["year2"]]
    flips = [r for r in pairs if float(r["gap"]) > 0]
    sections += [f"Removing one year from scoring reversed the gap in "
                 f"{sum(float(r['gap']) > 0 for r in singles)} of {len(singles)} cases. "
                 f"Removing two years reversed it in {len(flips)} of {len(pairs)} cases. "
                 "All fits and choices remain fixed. [All omissions](omissions.csv).",
                 table(["First omitted", "Second omitted", "Remaining gap"],
                       [[r["year1"], r["year2"], f"{float(r['gap']):+.5f}"] for r in flips]),
                 "## One rule or annual selection?",
                 "The selectors compare seven rules. Fixed methods keep one rule throughout, "
                 "refitting coefficients monthly. The combinations use all seven forecasts each "
                 "month. Tail loss here means the largest observed absolute error.",
                 table(["Continuous 1982–2024", "MAE", "Median absolute error", "Worst absolute error"],
                       [[NAMES[r["method"]], *[f"{float(r[k]):.5f}" for k in
                         ("mae", "median_absolute", "worst_absolute")]]
                        for r in rows("benchmarks") if r["first"] == "1982"]),
                 "The [combined CSV](benchmarks.csv) also contains the six shorter histories. "
                 "Payroll errors are in thousands of jobs. Errors are reported separately for each series.",
                 "## Rounding sensitivity",
                 f"Across {len(draws)} synthetic histories, the 1991 decision pair changed in "
                 f"{sum(r['same_pair_1991']=='0' for r in draws)} cases and the 2000 pair changed in "
                 f"{sum(r['same_pair_2000']=='0' for r in draws)}. These are sensitivity checks "
                 "under a particular rounding model. The ranges are descriptive.",
                 table(["Forward targets", "Minimum gap", "Maximum gap", "Negative gaps"],
                       [[title, f"{min(values):+.8f}", f"{max(values):+.8f}", sum(v < 0 for v in values)]
                        for title, field in (("Archived", "fixed_score_gap"), ("Synthetic", "synthetic_gap"))
                        for values in [[float(r[field]) for r in draws]]])]
    return "\n\n".join(sections)+"\n"


def fingerprint():
    names = ["early_dates.csv", "early_levels.txt", *(n+".csv" for n in TABLES)]
    return manifest_text((ARCHIVE.relative_to(ROOT)/n, file_hash(ARCHIVE/n)) for n in names)


def check():
    require(fingerprint() == (ARCHIVE/"evidence.sha256").read_text(encoding="ascii"),
            "Historical evidence changed. Inspect git diff -- research/history")
    require(report(ARCHIVE) == (ARCHIVE/"TABLES.md").read_text(encoding="utf-8"),
            "Historical report does not match its archived tables")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"TABLES.md").write_text(report(ARCHIVE), encoding="utf-8")
