"""Format and integrity-check the exploratory supplement separately from the primary study."""
from collections import Counter

from audit import ROOT, require
from integrity import file_hash, manifest_text
from revision_study import TABLES, OUT
from study_data import FOLDER
from study_report import read, table, MODELS, display

DIAG = FOLDER/"diagnostics"
NAMES = {**MODELS, "original": "Original selector", "refreshed": "Refreshed selector",
         "equal_mean": "Mean of seven", "cross_median": "Median of seven",
         "expanding_mean": "Expanding mean"}
POLICY = {"original":"Original", "training":"Training only", "inputs":"Validation inputs only",
          "joint":"Joint refresh", "label":"Inputs through label release",
          "training_label":"Training + inputs through label¹", "monthly":"Monthly update²"}


def report(folder):
    data = {k: read(folder/(k+".csv")) for k in TABLES}
    parts = ["# Validation and influence diagnostics",
             "**Exploratory.** These calculations followed the [original evaluation](../README.md). "
             "They use the same outcomes. Each panel contains 144 monthly targets. "
             "The units are percentage points of industrial production growth or thousands of jobs. "
             "Lower MAE is better. See [the methods](README.md) and "
             "[the annual decisions](choices.csv) for definitions."]
    for s in data["mechanisms"]:
        if s["policy"] != "original":
            continue
        dp = 5 if s["unit"]=="pp" else 3
        def group(name):
            return [r for r in data[name] if (r["series"],r["start"])==(s["series"],s["start"])]
        def fmt(x, signed=False):
            return format(float(x), ("+" if signed else "")+f",.{dp}f") if x!="" else "—"
        records = group("mechanisms")
        gaps = {r["policy"]:float(r["gap"]) for r in records}
        interaction = gaps["joint"]-gaps["training"]-gaps["inputs"]
        parts.extend([f"## {display(s)} · {s['unit']}",
                      "Each row compares with original validation. Conditional gaps average only "
                      "months in which the two selectors chose different rules. The monthly "
                      "update also changes deployment, so its conditional gap is omitted.",
                      table(["Policy","Switches","MAE","Gap","Conditional gap","Better / worse / tied"],
                            [[POLICY[r["policy"]],r["switches"],fmt(r["mae"]),fmt(r["gap"],True),
                              fmt(r["conditional_gap"],True) if r["policy"]!="monthly" else "—",
                              " / ".join(r[k] for k in ("wins","losses","ties"))] for r in records]),
                      f"Interaction (joint gap minus both separate gaps) = **{fmt(interaction,True)}**. "
                      "¹ Training uses revisions available by January. Validation inputs are updated through "
                      "the target’s first release. ² Training uses revisions available at each fit during validation and deployment.",
                      table(["Forecast","MAE","Median absolute error","Worst absolute error","Minus refreshed MAE"],
                            [[NAMES[r["method"]],fmt(r["mae"]),fmt(r["median"]),fmt(r["worst"]),
                              fmt(r["minus_refreshed"],True)] for r in group("benchmarks")])])
    grid = data["calendar"]
    counts = Counter((float(r["gap"])>0)-(float(r["gap"])<0) for r in grid)
    parts.extend(["## Validation calendar · total production, 1992–2003",
                  f"Of {len(grid)} overlapping scenarios, {counts[-1]} favored refreshing, "
                  f"{counts[1]} favored original validation and {counts[0]} tied. "
                  "The January decisions below use 12 full years. [All start months](calendar.csv) "
                  "include partial first and last years for non-January decisions.",
                  table(["Months","Switches","Original MAE","Refreshed MAE","Gap (pp)"],
                        [[r["window"],r["disagree"],f"{float(r['original_mae']):.5f}",
                          f"{float(r['refreshed_mae']):.5f}",f"{float(r['gap']):+.5f}"]
                         for r in grid if r["anchor"]=="1"])])
    obs = data["observations"]
    local = data["local"]
    parts.extend(["## Revision influence · total production, 1992–2003",
                  f"Reversals occurred for {sum(int(r['sign_change']) for r in local)} of "
                  f"{len(local)} [single uses](local.csv) and {sum(int(r['rerun_sign_change']) for r in obs)} "
                  f"of {len(obs)} [distinct observation months](observations.csv). "
                  "Rows below are the union of flagged months. Dates identify the predictor month.",
                  table(["Month","Local reversal","Fixed deployment gap","Full replay gap","Full reversal"],
                        [[r["observation"],"Yes" if r["flagged_local"]=="1" else "No",
                          f"{float(r['fixed_deployment_gap_pp']):+.6f}",f"{float(r['rerun_gap_pp']):+.6f}",
                          "Yes" if r["rerun_sign_change"]=="1" else "No"]
                         for r in obs if '1' in (r["flagged_local"],r["rerun_sign_change"])])])
    return "\n\n".join(parts)+"\n"


def fingerprint():
    return manifest_text(((DIAG/(n+".csv")).relative_to(ROOT), file_hash(DIAG/(n+".csv")))
                         for n in TABLES)


def check():
    require(fingerprint()==(DIAG/"evidence.sha256").read_text(encoding="ascii"),
            "Supplement CSV mismatch. Inspect git diff -- research/diagnostics")
    require(report(DIAG)==(DIAG/"TABLES.md").read_text(encoding="utf-8"),
            "Supplement Markdown tables do not match the CSVs")


if __name__=="__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"TABLES.md").write_text(report(DIAG),encoding="utf-8")
