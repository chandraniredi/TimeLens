"""Build Markdown tables from the verified CSVs, with no hand-transcribed cells."""
import csv
from statistics import fmean

from audit import ROOT, require
from integrity import file_hash, manifest_text
from study_data import FOLDER

TABLES = ("summary", "decisions", "standalone", "timing")
CASES = {"seven": "Seven", "four": "Four", "add_mean12": "Four + mean (latest)",
         "add_median12": "Four + median (latest)", "add_huber": "Four + Huber",
         "add_first_mean12": "Four + mean (first)", "add_first_median12": "Four + median (first)",
         "bounded": "Seven, bounded", "average": "Seven, averaged",
         "four_23": "Four, 23 months", "four_bound": "Four, bounded"}
MODELS = {"persistence": "Persistence", "mean2": "Two-month mean", "ar1": "AR(1)",
          "ridge2": "Two-lag Ridge", "ols2": "Two-lag OLS", "huber": "Huber",
          "mean12": "Mean (latest)", "median12": "Median (latest)",
          "first_mean12": "Mean (first)", "first_median12": "Median (first)"}


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table(header, rows):
    def line(items):
        return "| " + " | ".join(map(str, items)) + " |"
    return "\n".join([line(header), line(["---"] + ["---:"]*(len(header)-1)),
                      *(line(r) for r in rows)])


def v1_table():
    data = read(ROOT/"extension"/"metrics.csv")
    rows = []
    for name in list(MODELS)[:5]:
        cells = [float(r[k]) for r in data if r["model"] == name
                 for k in ("first_mae_k", "third_mae_k")]
        rows.append([MODELS[name], *cells])
    for j in range(1,5):
        best = min(row[j] for row in rows)
        for row in rows:
            value = f"{row[j]:,.2f}"
            row[j] = f"**{value}**" if row[j] == best else value
    return table(["Method", "First MAE", "Third MAE", "First MAE excluding 2020",
                  "Third MAE excluding 2020"], rows)


def display(d):
    return f"{d['series']} {d['start']}–{int(d['start'])+11}"


def report(folder):
    summary, decisions, models, timing = (read(folder/(k+".csv")) for k in TABLES)
    parts = ["# Evidence tables", "Generated from [policy results](summary.csv), "
             "[decisions](decisions.csv), [standalone scores](standalone.csv) and "
             "[timing diagnostics](timing.csv). Read the [interpretation](README.md) "
             "and [design](PLAN.md) alongside these figures.",
             "MAE is mean absolute error. The gap is refreshed minus original MAE. "
             "Negative values favor refreshing. Each full run covers 144 target months and "
             "12 January decisions. Margins are validation MAE of the runner-up minus "
             "the selected model. Deletions count changes when one of the 24 monthly "
             "validation scores is dropped, keeping every fit fixed. In the averaging "
             "experiment disagreement counts refer to the underlying single winners.",
             "## Primary comparison and transfer checks",
             "Percentage points of monthly growth. Only the first row is primary. "
             "The other production series and periods are secondary."]
    def metrics(r, precision):
        def fmt(k):
            return format(float(r[k]), f",.{precision}f")
        return [r["disagree"]+"/"+r["years"], fmt("original_mae"), fmt("refreshed_mae"),
                format(float(r["gap"]), f"+,.{precision}f"),
                fmt("original_median"), fmt("refreshed_median"),
                fmt("original_worst"), fmt("refreshed_worst")]
    header = ["Differ", "Orig. MAE", "Ref. MAE", "Gap", "Orig. median", "Ref. median",
              "Orig. worst", "Ref. worst"]
    main = [r for r in summary if r["case"]=="seven" and r["sample"]=="all"]
    parts.append(table(["Series"]+header, [[display(r), *metrics(r,5)] for r in main if r["unit"]=="pp"]))

    def margins(series, start, case, precision):
        rows = []
        for r in decisions:
            if (r["series"], r["start"], r["case"]) != (series, start, case):
                continue
            if r["original"] == r["refreshed"]:
                continue
            row = [r["year"]]
            for p in ("original", "refreshed"):
                row.extend([MODELS[r[p]], format(float(r[p+"_margin"]), f".{precision}f"),
                            r[p+"_changes"], format(float(r[p+"_mae"]), f",.{precision}f")])
            row.append(format(float(r["gap"]), f"+,.{precision}f"))
            rows.append(row)
        return table(["Year", "Original", "Margin", "Deletions", "MAE",
                      "Refreshed", "Margin", "Deletions", "MAE", "Gap"], rows)

    parts += ["## Years of disagreement", "### Primary seven-rule decisions in percentage points",
              margins("Total","1992","seven",5),
              "### Original four-rule payroll decisions in thousands of jobs",
              margins("Payroll","2013","four",3),
              "### Expanded seven-rule payroll decisions in thousands of jobs",
              margins("Payroll","2013","seven",3)]
    parts += ["## Sensitivity to individual years",
              "This exploratory check excludes one year at a time from the primary score. "
              "Every row retains 132 observations with the same fitted models and annual choices. "
              "These gaps describe dependence on this historical sample."]
    yearly = [r for r in decisions if r["series"]=="Total" and r["start"]=="1992" and r["case"]=="seven"]
    parts.append(table(["Omitted year", "Gap in percentage points"],
                       [[r["year"], f"{fmean(float(q['gap']) for q in yearly if q!=r):+.6f}"]
                        for r in yearly]))
    parts += ["## Training revisions in isolation",
              "Payroll error changes in thousands of jobs. Frozen rows keep original inputs. "
              "Available rows use updates visible at each fit. Future rows replace one "
              "additional field with the third estimate. The query and scaler stay fixed."]
    rows = []
    for bound in ("False", "True"):
        for omit in (False, True):
            keep = [r for r in timing if r["bounded"]==bound and
                    not (omit and r["month"].startswith("2020"))]
            rows.append(["Training range" if bound=="True" else "None", len(keep),
                         *(f"{fmean(float(r[k]) for r in keep):+.6f}"
                           for k in ("available_minus_frozen", "future_minus_available"))])
    parts.append(table(["Bound", "Months", "Available − frozen", "Future − available"], rows))
    parts += ["## All specifications", "The four candidates include persistence, the two-month "
              "mean, AR(1) and Ridge. The seven-rule set adds a 12-month mean and median using the latest "
              "eligible estimates, and Huber regression. First and latest refer to the "
              "12-month summaries. Standalone forecasts use each model for every month."]
    for block in [*main, next(r for r in summary if r["sample"]=="without_2020")]:
        def matches(r):
            return all(r[k] == block[k] for k in ("series","start","sample"))
        precision = 5 if block["unit"]=="pp" else 3
        suffix = " excluding 2020 from scoring" if block["sample"]!="all" else ""
        parts += [f"### {display(block)}{suffix} · {block['unit']}",
                  table(["Policy"]+header, [[CASES[r["case"]], *metrics(r, precision)]
                                           for r in summary if matches(r)]),
                  table(["Standalone model", "MAE", "Median absolute error", "Worst absolute error"],
                        [[MODELS[r["model"]], *(format(float(r[k]), f",.{precision}f")
                          for k in ("mae","median","worst"))] for r in models if matches(r)])]
    return "\n\n".join(parts)+"\n"


def fingerprint():
    names = ["PLAN.md", "g17_dates.csv", "g17_levels.txt", *(t+".csv" for t in TABLES)]
    return manifest_text((FOLDER.relative_to(ROOT)/name, file_hash(FOLDER/name)) for name in names)


def verify_research():
    require(fingerprint() == (FOLDER/"evidence.sha256").read_text(encoding="ascii"),
            "The study files differ from the checksums in research/evidence.sha256.")
    require(report(FOLDER) == (FOLDER/"TABLES.md").read_text(encoding="utf-8"),
            "The research tables disagree with their sources")
    require(v1_table() in (ROOT/"REPORT.md").read_text(encoding="utf-8"),
            "The payroll benchmark table disagrees with the original metrics")


if __name__ == "__main__":
    out = ROOT/"reproduced"/"research"
    out.mkdir(parents=True, exist_ok=True)
    (out/"TABLES.md").write_text(report(FOLDER), encoding="utf-8")
    (out/"payroll_table.md").write_text(v1_table()+"\n", encoding="utf-8")
