"""End-to-end invariants independent of which method wins."""
from statistics import fmean
import unittest

from audit import ROOT
from diagnostic import score, summarize
from extended_audit import archive, START, STOP
from operational import replay_period
from influence import influence


class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = archive()
        cls.fs, cls.trace, cls.decisions = replay_period(data, START, STOP)
        cls.errors, cls.pairs = score(data, cls.fs, START, STOP)
        cls.summaries = summarize(cls.fs, cls.errors, cls.pairs)
        cls.diagnostics = influence(data, cls.fs, cls.errors, cls.pairs, START)

    def test_complete_support(self):
        self.assertEqual((len(self.fs), len(self.trace), len(self.decisions),
                          len(self.errors), len(self.pairs)), (144, 1152, 48, 144, 288))
        self.assertEqual(len({r["eligible_sha256"] for r in self.fs}), 144)
        self.assertEqual([r["n_train"] for r in self.fs], list(range(106, 250)))
        for f, e in zip(self.fs, self.errors, strict=True):
            self.assertEqual(f["month"], e["month"])
            self.assertEqual(e["gap_k"], abs(f[f["refreshed_choice"]]-e["first_k"])
                             -abs(f[f["original_choice"]]-e["first_k"]))

    def test_report_benchmark_table(self):
        # Checking only the CSVs misses transcription errors in the research report.
        report = (ROOT/"REPORT.md").read_text(encoding="utf-8")
        metrics = {(r["cohort"], r["model"]): r for r in self.summaries["metrics"]}
        labels = {"persistence": "Persistence", "mean2": "Two-month mean",
                  "ar1": "AR(1)", "ridge2": "Two-lag Ridge", "ols2": "Two-lag OLS"}
        for model, label in labels.items():
            rows = [line for line in report.splitlines() if line.startswith(f"| {label} |")]
            self.assertEqual(len(rows), 1, label)
            actual = [cell.strip().replace("**", "") for cell in rows[0].split("|")[2:-1]]
            expected = [f"{metrics[c, model][k]:,.2f}" for c in ("all", "without_2020")
                        for k in ("first_mae_k", "third_mae_k")]
            self.assertEqual(actual, expected, label)

    def test_fixed_fits_and_input_attribution(self):
        index = {f["month"]: f for f in self.fs}
        for r in self.pairs:
            f = index[r["month"]]
            self.assertAlmostEqual(f[r["model"]], r["pred_B_k"])
            for fit, a, b in (("original", "B", "D"), ("revised", "E", "C")):
                for x, key in ((f, a), (r, b)):
                    prefix = "" if key in "BE" else "revised_"
                    pred = r[fit+"_intercept"] + sum(
                        r[f"{fit}_beta{j}"]*x[f"{prefix}lag{j}_k"] for j in (1, 2))
                    self.assertAlmostEqual(pred, r[f"pred_{key}_k"])
            self.assertAlmostEqual(r["pred_input_k"], r["lag1_effect_k"]+r["lag2_effect_k"])

    def test_scoring_only_omissions(self):
        gaps = [r["gap_k"] for r in self.errors]
        for row in self.summaries["omissions"]:
            kept = [r["gap_k"] for r in self.errors if r["month"][:4] != row["omit"]]
            self.assertEqual(len(kept), row["n"])
            self.assertAlmostEqual(fmean(kept), row["gap_k"])
        for i, d in enumerate(self.diagnostics):
            self.assertAlmostEqual(d["gap_without_month_k"], fmean(gaps[:i]+gaps[i+1:]))
            self.assertAlmostEqual(d["prior_fit_k"]+d["gain"]*d["latest_residual_k"], d["ridge_k"])
