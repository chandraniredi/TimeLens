"""Format the model selection and benchmark comparisons from saved results."""
from statistics import fmean

from audit import ROOT, require
from integrity import file_hash, manifest_text
from stability import ARCHIVE, OUT, TABLES
from study_report import read, table


def fingerprint():
    return manifest_text(((ARCHIVE/(name+".csv")).relative_to(ROOT),
                          file_hash(ARCHIVE/(name+".csv"))) for name in TABLES)


def report(folder):
    data = {k: read(folder/(k+".csv")) for k in TABLES}
    def history(k, year):
        return [r for r in data[k] if int(r["first"]) == year]

    def num(r, k, signed=False):
        return format(float(r[k]), "+.5f" if signed else ".5f")

    omissions = data["omissions"]
    flips = [r for r in omissions if float(r["gap"]) > 0]
    oldest = [r for r in omissions if r["omitted"] == f"{int(r['year'])-2}-01"]
    parts = ["# Stability checks", "Read the [design and interpretation](README.md). "
             "These comparisons reuse historical US industrial production. MAE is in "
             "percentage points. Negative gaps favor refreshing.",
             "## Single validation omissions",
             f"{len(flips)} of {len(omissions)} [one-score omissions](omissions.csv) "
             "reverse the primary gap. Removing only the oldest score changes the sign in "
             f"{sum(float(r['gap'])>0 for r in oldest)} of {len(oldest)} decisions. "
             "All 144 forward months stay in the score.",
             table(["Decision", "Removed score", "Original", "Refreshed", "12-year gap"],
                   [[r["year"], r["omitted"], r["original"], r["refreshed"], num(r, "gap", True)]
                    for r in flips]),
             "## January 2000 ranking",
             "The four columns after Rule show validation MAE. The final column is the "
             "[forward MAE](trace.csv) in 2000 if that rule is selected.",
             table(["Rule", "Original 24", "Refreshed 24", "Original 23", "Refreshed 23", "Forward"],
                   [[r["rule"], *[num(r, k) for k in ("original24", "refreshed24", "original23",
                                                     "refreshed23", "forward2000")]] for r in data["trace"]]),
             "## Candidate sets",
             "The baseline includes persistence, the two-month mean, AR(1) and Ridge. Each January ranking uses 24 months. "
             "Each pair of columns shows the number of disagreements and the [refreshed minus original gap](pools.csv).",
             table(["Added", "1992–2003", "Gap", "1982–2024", "Gap"],
                   [[a["added"], a["switches"], num(a, "gap", True), b["switches"], num(b, "gap", True)]
                    for a, b in zip(history("pools", 1992), history("pools", 1982), strict=True)])]
    changes, calendars, fixed = [], [], []
    for first in (1992, 1982):
        panel = "1992–2003" if first == 1992 else "1982–2024"
        jan = {(int(r["width"]),r["year"]): r for r in history("january", first)}
        schedules = history("schedules", first)
        base = history("benchmarks", first)[0]
        for n in ("4", "7"):
            orig, ref = "original"+n, "refreshed"+n
            pairs = [(v, jan[w-1,y]) for (w, y),v in jan.items() if w > 12]
            compare = lambda k: sum(a[k]!=b[k] for a,b in pairs)
            changes.append([panel,n,len(pairs),compare(orig),compare(ref)])
            diff = [float(r["gap"+n]) for r in schedules]
            calendars.append([panel,n,sum(g<0 for g in diff),sum(g>0 for g in diff),sum(g==0 for g in diff),
                              sum(float(r["omitted"+n])<0 for r in schedules)])
            for k in (orig,ref):
                january = [r for r in schedules if r["anchor"]=="1"]
                best = min(january, key=lambda r: float(r[k]))
                fixed.append([panel,k,num(base,"huber"),num(base,"expanding_median"),best["width"],
                              num(best,k),sum(float(r[k])<float(base["huber"]) for r in january)])
    parts.extend(["## One extra validation month",
                  "The counts compare January winners at adjacent validation lengths from 12 to 36 months. "
                  "Each [comparison](january.csv) holds the year, policy and pool fixed.",
                  table(["Period","Rules","Pairs","Original changes","Refreshed changes"],changes),
                  "## Schedule sensitivity",
                  "Each row covers [300 schedules](schedules.csv). The last column drops 2000 "
                  "from primary scoring or 1991 and 2000 from continuous scoring. Choices stay fixed.",
                  table(["Period","Rules","Lower","Higher","Ties","Lower after omissions"],calendars),
                  "## Fixed rules versus January selection",
                  "The [fixed rules](benchmarks.csv) face the same targets. The best width is "
                  "identified retrospectively. The final column counts strict MAE wins over Huber "
                  "among 25 January schedules.",
                  table(["Period","Policy","Huber","Median","Best width","Best MAE","Wins"],fixed)])
    # The Huber comparison is separate from the gap between selection policies.
    huber = float(history("benchmarks", 1982)[0]["huber"])
    versus = []
    for r in history("pools", 1982):
        a, b = float(r["original_mae"]), float(r["refreshed_mae"])
        versus.append([r["added"], f"{a:.8f}", f"{b:.8f}", f"{a-huber:+.8f}", f"{b-huber:+.8f}"])
    years = data["yearly"]
    def mean(row, key):
        return fmean(float(r[key+"_mae"]) for r in years) if row is None else float(row[key+"_without"])
    contrasts = []
    for row in [None, *years]:
        a, b, h = [mean(row, key) for key in ("original","refreshed","huber")]
        contrasts.append(["None" if row is None else row["year"], f"{a:.5f}", f"{b:.5f}", f"{h:.5f}",
                          f"{a-h:+.5f}", f"{b-h:+.5f}", f"{b-a:+.5f}"])
    parts.extend(["## Comparing all eight pools with Huber",
                  f"1982–2024, January, 24 months only. Fixed Huber MAE is {huber:.8f} pp. "
                  "More digits distinguish a near tie. Negative differences favor selection.",
                  table(["Added to core","Original","Refreshed","Original − Huber","Refreshed − Huber"], versus),
                  "## What if the selectors agree?",
                  "Seven rules, same January schedule. The first row includes all 516 months. "
                  "Each remaining row omits 12 months only from scoring, keeping all fits and "
                  "choices. The [annual errors](yearly.csv) include the year itself. Differences "
                  "use unrounded values. The benchmark and the 2009 example were identified in hindsight.",
                  table(["Year omitted","Original","Refreshed","Huber","Original − Huber",
                         "Refreshed − Huber","Refreshed − original"], contrasts)])
    return "\n\n".join(parts)+"\n"


def check():
    require((ARCHIVE/"evidence.sha256").read_text(encoding="ascii")==fingerprint(),
            "Changed stability reference. Inspect git diff -- research/stability")
    require((ARCHIVE/"TABLES.md").read_text(encoding="utf-8")==report(ARCHIVE),
            "Stability report differs from the verified CSVs")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"TABLES.md").write_text(report(ARCHIVE), encoding="utf-8")
