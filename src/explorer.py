"""Assemble one offline HTML report from the immutable, verified evidence tables."""
import csv
import json
from audit import ROOT, require
from integrity import check
from study_report import FOLDER, verify_research
import revision_report
import history_report
import stability_report


def number(s):
    try:
        return int(s)
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return s


def build(destination):
    check()
    verify_research()
    revision_report.check()
    history_report.check()
    stability_report.check()
    data = {"diagnostics": {}, "long": {}, "stability": {}}
    for name in stability_report.TABLES:
        path = stability_report.ARCHIVE/(name+".csv")
        with path.open(encoding="utf-8", newline="") as f:
            data["stability"][name] = [{k: number(v) for k, v in r.items()} for r in csv.DictReader(f)]
    data["stability_manifest"] = (stability_report.ARCHIVE/"evidence.sha256").read_text(encoding="ascii")
    for name in history_report.TABLES:
        path = history_report.ARCHIVE/(name+".csv")
        with path.open(encoding="utf-8", newline="") as f:
            data["long"][name] = [{k: number(v) for k, v in r.items()} for r in csv.DictReader(f)]
    data["long_manifest"] = (history_report.ARCHIVE/"evidence.sha256").read_text(encoding="ascii")
    for name in revision_report.TABLES:
        path = revision_report.DIAG/(name+".csv")
        with path.open(encoding="utf-8", newline="") as f:
            data["diagnostics"][name] = [{k: number(v) for k, v in r.items()} for r in csv.DictReader(f)]
    data["diagnostic_manifest"] = (revision_report.DIAG/"evidence.sha256").read_text(encoding="ascii")
    for name in ("summary", "decisions", "standalone"):
        with (FOLDER/(name+".csv")).open(encoding="utf-8", newline="") as f:
            data["study_"+name] = [{k: number(v) for k, v in r.items()} for r in csv.DictReader(f)]
    data["study_plan"] = (FOLDER/"PLAN.md").read_text(encoding="utf-8")
    data["study_manifest"] = (FOLDER/"evidence.sha256").read_text(encoding="ascii")
    for path in sorted((ROOT/"extension").glob("*.csv")):
        with path.open(encoding="utf-8", newline="") as f:
            data[path.stem] = [{k: number(v) for k, v in row.items()} for row in csv.DictReader(f)]
    data["manifest"] = (ROOT/"evidence.sha256").read_text(encoding="ascii")
    data["protocol"] = (ROOT/"PROTOCOL.md").read_text(encoding="utf-8")
    data["units"] = "Thousands of jobs, monthly US payroll change, seasonally adjusted"
    keys = [r["month"] for r in data["forecasts"]]
    require(len(set(keys)) == len(keys) == 144, "Bad forecast keys")
    for key in ("influence", "errors"):
        require([r["month"] for r in data[key]] == keys, "Table order mismatch")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    directory = ROOT/"explorer"
    html = (directory/"view.html").read_text(encoding="utf-8")
    for marker, file in (("/*STYLE*/", "style.css"), ("/*TRANSFER*/", "transfer.js"),
                         ("/*SENSITIVITY*/", "sensitivity.js"), ("/*HISTORY*/", "history.js"),
                         ("/*STABILITY*/", "stability.js"), ("/*LOGIC*/", "view.js")):
        html = html.replace(marker, (directory/file).read_text(encoding="utf-8"))
    html = html.replace("PAYLOAD", payload.replace("<", r"\u003c"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html, encoding="utf-8", newline="\n")
    print("Offline study:", destination)


if __name__ == "__main__":
    build(ROOT/"reproduced"/"TimeLens.html")
