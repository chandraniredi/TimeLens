"""Recompute both studies and the exploratory supplement, checking every saved output field."""
import csv
from math import isclose
from pathlib import Path
from subprocess import run
import sys

ROOT = Path(__file__).resolve().parent


def same(a, b):
    try:
        return a == b or isclose(float(a), float(b), rel_tol=1e-12, abs_tol=1e-8)
    except ValueError:
        return False


def check_table(file, new_rows):
    with file.open(encoding="utf-8", newline="") as saved:
        for i, (reference, new) in enumerate(zip(csv.DictReader(saved), new_rows, strict=True), 2):
            if reference.keys() != new.keys():
                raise ValueError(f"Columns differ in {file}")
            for column in reference:
                if not same(reference[column], new[column]):
                    raise ValueError(f"{file}, line {i}, {column}: {reference[column]} vs {new[column]}")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    from integrity import check
    check()
    from study_report import TABLES, verify_research
    verify_research()
    import revision_report
    revision_report.check()
    import long_history
    import history_report
    history_report.check()
    import stability
    import stability_report
    stability_report.check()
    for args in (["-m", "unittest", "discover", "-s", "src"], ["src/run.py", "--out", "reproduced"], ["src/crosscheck.py"]):
        run([sys.executable, *args], cwd=ROOT, check=True)
    for file in sorted((ROOT / "results").glob("*.csv")):
        with (ROOT / "reproduced" / file.name).open(encoding="utf-8", newline="") as f:
            check_table(file, csv.DictReader(f))
    from compare import compare
    check_table(ROOT / "analysis" / "matched.csv", compare())
    from evaluate import evaluate
    new = ROOT / "reproduced" / "extension"
    evaluate(new)
    for file in sorted((ROOT / "extension").glob("*.csv")):
        with (new / file.name).open(encoding="utf-8", newline="") as f:
            check_table(file, csv.DictReader(f))
    print("Verified pilot, matched fits, extension and source hashes.")
    from study import compute
    from study_data import FOLDER
    output = ROOT/"reproduced"/"research"
    compute(output)
    for name in TABLES:
        with (output/(name+".csv")).open(encoding="utf-8", newline="") as f:
            check_table(FOLDER/(name+".csv"), csv.DictReader(f))
    print("Verified the research tables, annual decisions and timing checks.")
    import revision_study
    revision_study.compute()
    for name in revision_study.TABLES:
        with (revision_study.OUT/(name+".csv")).open(encoding="utf-8", newline="") as f:
            check_table(revision_report.DIAG/(name+".csv"), csv.DictReader(f))
    print("Verified mechanisms, benchmarks, validation calendar and revision influence.")
    long_history.compute()
    for name in long_history.TABLES:
        with (long_history.OUT/(name+".csv")).open(encoding="utf-8", newline="") as f:
            check_table(long_history.ARCHIVE/(name+".csv"), csv.DictReader(f))
    print("Verified the 43-year replay, restarts, combined benchmarks, omissions and rounding checks.")
    stability.compute()
    for name in stability.TABLES:
        with (stability.OUT/(name+".csv")).open(encoding="utf-8", newline="") as f:
            check_table(stability.ARCHIVE/(name+".csv"), csv.DictReader(f))
    print("Verified stability, candidate sets, calendar comparisons and single omissions.")
    from explorer import build
    build(ROOT / "reproduced" / "TimeLens.html")
