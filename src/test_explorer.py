"""Check the embedded evidence, interface controls and offline HTML against a fresh build."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from explorer import build
from integrity import ROOT


class Explorer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as directory:
            dest = Path(directory)/"TimeLens.html"
            build(dest)
            cls.page = dest.read_text(encoding="utf-8")
        cls.data = json.loads(cls.page.split('id="data">',1)[1].split("</script>",1)[0])

    def test_standalone(self):
        self.assertNotIn("<script src", self.page)
        self.assertNotIn("PAYLOAD", self.page)
        self.assertEqual(self.page.count("button data-view="), 8)
        self.assertEqual(self.data["manifest"], (ROOT/"evidence.sha256").read_text(encoding="ascii"))
        self.assertEqual(len(self.data["paired"]), 288)

    def test_all_scores_and_timestamps(self):
        ledger = {(r["month"], r["release"]):r for r in self.data["ledger"]}
        self.assertEqual(len(ledger), 756)
        for f, e in zip(self.data["forecasts"], self.data["errors"], strict=True):
            self.assertEqual(f["month"], e["month"])
            for name, version in (("first",1), ("third",3)):
                record = ledger[f["month"], version]
                self.assertLess(f["cutoff_et"], record["available_by_et"])
                self.assertEqual(e[f"{name}_k"], record["value_k"])
                for method in ("ar1", "ridge2", "ols2", "persistence", "mean2"):
                    self.assertAlmostEqual(e[f"{name}_{method}_k"], abs(f[method]-record["value_k"]))

    def test_transfer_study(self):
        self.assertNotIn("/*TRANSFER*/", self.page)
        panels = [r for r in self.data["study_summary"] if r["case"]=="seven" and r["sample"]=="all"]
        self.assertEqual(len(panels), 6)
        for s in panels:
            rows = [r for r in self.data["study_decisions"]
                    if (r["series"], r["start"], r["case"]) == (s["series"], s["start"], "seven")]
            self.assertEqual([r["year"] for r in rows], list(range(s["start"], s["start"]+12)))
            self.assertAlmostEqual(sum(r["gap"] for r in rows)/12, s["gap"])
            self.assertEqual(sum(r["original"]!=r["refreshed"] for r in rows), s["disagree"])

    def test_sensitivity(self):
        self.assertNotIn("/*SENSITIVITY*/", self.page)
        path = ROOT/"research"/"diagnostics"
        self.assertEqual(self.data["diagnostic_manifest"], (path/"evidence.sha256").read_text("ascii"))
        rows = self.data["diagnostics"]
        self.assertEqual({k: len(v) for k,v in rows.items()},
                         dict(calendar=300, choices=504, mechanisms=42, benchmarks=72,
                              local=276, observations=155))
        grid = {(r["window"],r["anchor"]): r for r in rows["calendar"]}
        self.assertEqual(set(grid), {(w,m) for w in range(12,37) for m in range(1,13)})
        primary = next(r for r in self.data["study_summary"] if r["case"]=="seven"
                       and r["start"]==1992 and r["series"]=="Total" and r["sample"]=="all")
        self.assertAlmostEqual(grid[24,1]["gap"], primary["gap"])
        for r in rows["calendar"]:
            self.assertAlmostEqual(r["refreshed_mae"] - r["original_mae"], r["gap"])

    def test_long_history(self):
        self.assertNotIn("/*HISTORY*/", self.page)
        path = ROOT/"research"/"history"
        self.assertEqual(self.data["long_manifest"], (path/"evidence.sha256").read_text("ascii"))
        rows = self.data["long"]
        for name in ("continuous_annual","restart_annual"):
            self.assertEqual(len(rows[name]),86)
            self.assertEqual({(r["year"],r["pool"]) for r in rows[name]},
                             {(y,n) for y in range(1982,2025) for n in (4,7)})
        self.assertEqual(len(rows["precision"]),512)
        self.assertEqual(len(rows["omissions"]),946)

    def test_release_explorer_matches_build(self):
        saved = (ROOT / "docs" / "TimeLens.html").read_bytes()
        self.assertEqual(saved, self.page.encode("utf-8"))
