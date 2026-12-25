"""Verify the new comparisons against frozen choices and direct calculations."""
import unittest

import numpy as np

from long_history import growth, source
from robust import SEVEN, january, CASES, predictions
from stability import ARCHIVE, decide
from study_report import read
from stability_report import check


class Stability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = growth(source()[0])
        cls.jan = read(ARCHIVE / "january.csv")
        cls.grid = read(ARCHIVE / "schedules.csv")
        cls.deletions = read(ARCHIVE / "omissions.csv")
        cls.planned = {int(r["year"]):r for r in read(ARCHIVE.parent/"decisions.csv")
                       if (r["series"], r["start"], r["case"]) == ("Total","1992","seven")}

    def test_archive_and_coverage(self):
        check()
        self.assertEqual(len(self.grid), 600)
        self.assertEqual({(int(r["first"]),int(r["anchor"]),int(r["width"])) for r in self.grid},
                         {(y,m,k) for y in (1982,1992) for m in range(1,13) for k in range(12,37)})
        self.assertEqual(len(self.jan), 25*55)
        np.testing.assert_array_equal(decide(np.zeros((2,7)), [1,3,5]),[1,1])

    def test_all_deletion_choices_against_saved_study(self):
        self.assertEqual(len(self.deletions), 288)
        self.assertEqual(len({(r["year"], r["omitted"]) for r in self.deletions}),288)
        for yr, prior in self.planned.items():
            block = [r for r in self.deletions if int(r["year"])==yr]
            self.assertEqual(len(block),24)
            for key in ("original","refreshed"):
                votes = dict(pair.split("=") for pair in prior[key+"_votes"].split())
                self.assertEqual({r[key]: str(sum(s[key]==r[key] for s in block)) for r in block}, votes)
        self.assertEqual(sum(float(r["gap"])>0 for r in self.deletions),8)
        oldest = self.deletions[::24]
        self.assertEqual([r["year"] for r in oldest if float(r["gap"])>0], ["2000"])

    def test_january_2000_counterfactual(self):
        series = self.series[120:372]
        d = 17*12
        _, raw = january(series, d, CASES[:1])
        errors = abs(raw[:, :, :7] - series[d-24:d, 0, None, None])
        np.testing.assert_array_equal(errors.mean(0).argmin(1), [4,2])
        np.testing.assert_array_equal(errors[1:].mean(0).argmin(1), [4,4])
        rows = read(ARCHIVE/"trace.csv")
        for i,r in enumerate(rows):
            self.assertEqual(r["rule"], SEVEN[i])
            self.assertAlmostEqual(float(r["refreshed_jan1998"]), errors[0,1,i])
            self.assertAlmostEqual(float(r["refreshed23"]),errors[1:,1,i].mean())
        # Replace only the refreshed 2000 winner. All 144 targets remain in scoring.
        gap = sum(float(row["gap"]) for yr,row in self.planned.items() if yr!=2000)/12
        r = self.deletions[8*24]
        self.assertEqual((r["year"],r["omitted"]),("2000","1998-01"))
        self.assertAlmostEqual(float(r["gap"]),gap)
        self.assertAlmostEqual(gap,0.00175021341)
        self.assertNotAlmostEqual(gap, gap*12/11)

    def test_primary_schedule_and_pool_invariance(self):
        old = {(r["anchor"],r["window"]):r for r in read(ARCHIVE.parent/"diagnostics"/"calendar.csv")}
        for r in self.grid:
            if r["first"]=="1992":
                a = old[r["anchor"],r["width"]]
                self.assertAlmostEqual(float(a["gap"]),float(r["gap7"]))
                self.assertEqual(a["disagree"],r["differ7"])
        pools = read(ARCHIVE/"pools.csv")
        self.assertEqual(len(pools),16)
        for r in pools:
            if r["added"] in ("none","mean12+median12+huber"):
                n="4" if r["added"]=="none" else "7"
                s=next(x for x in self.grid if x["first"]==r["first"] and x["anchor"]=="1" and x["width"]=="24")
                self.assertAlmostEqual(float(r["gap"]),float(s["gap"+n]))
                self.assertEqual(r["switches"],s["differ"+n])

    def test_rolling_assignment_and_visible_targets(self):
        # Rebuild a non-January schedule with explicit partial yearly blocks.
        v = self.series
        actual = next(r for r in self.grid if (r["first"],r["anchor"],r["width"])==("1982","11","15"))
        seen,loss = [],[]
        for d in range(106,len(v),12):
            guesses = np.array([[predictions(v,i)[:7], predictions(v,i,d)[:7]] for i in range(d-15,d)])
            ids = abs(guesses-v[d-15:d,0,None,None]).mean(0).argmin(1)
            for t in range(max(108,d),min(d+12,len(v))):
                seen.append(t)
                loss.append(abs(predictions(v,t)[ids]-v[t,0]))
        self.assertEqual(seen,list(range(108,len(v))))
        np.testing.assert_allclose(np.mean(loss,axis=0),[float(actual[k+"7"]) for k in ("original","refreshed")],atol=1e-9,rtol=0)

    def test_fixed_comparisons_and_changes(self):
        h=next(r for r in read(ARCHIVE/"benchmarks.csv") if r["first"]=="1982")
        huber,median=map(float,(h["huber"],h["expanding_median"]))
        earlier=[np.median(self.series[2:t,0]) for t in range(108,len(self.series))]
        self.assertAlmostEqual(abs(earlier-self.series[108:,0]).mean(),median)
        long=[r for r in self.grid if r["first"]=="1982"]
        for policy in ("original7","refreshed7","original4","refreshed4"):
            self.assertTrue(all(float(r[policy])>huber for r in long if r["anchor"]=="1"))
        improved=[r for r in long if float(r["gap7"])<0]
        self.assertEqual(len(improved),226)
        self.assertEqual(sum(float(r["refreshed7"])<huber for r in improved),16)
        self.assertEqual(sum(float(r["refreshed7"])>median for r in improved),176)
        self.assertEqual(sum(float(r["gap7"])*float(r["gap4"])<0 for r in long),131)

    def test_five_rule_exception_at_24_months(self):
        pools = [r for r in read(ARCHIVE/"pools.csv") if r["first"]=="1982"]
        h = next(float(r["huber"]) for r in read(ARCHIVE/"benchmarks.csv") if r["first"]=="1982")
        better = [(r["added"], p) for r in pools for p in ("original_mae", "refreshed_mae")
                  if float(r[p]) < h]
        self.assertEqual(better, [("median12", "refreshed_mae")])
        median = next(r for r in pools if r["added"]=="median12")
        self.assertAlmostEqual(float(median["refreshed_mae"])-h, -0.00000623, places=8)

    def test_all_scoring_exclusions_against_monthly_losses(self):
        # Compare unweighted annual averages with masked monthly errors from the other forecast path.
        rows = read(ARCHIVE/"yearly.csv")
        self.assertEqual([int(r["year"]) for r in rows], list(range(1982, 2025)))
        prior = [r for r in read(ARCHIVE.parent/"history"/"continuous_annual.csv") if r["pool"]=="7"]
        v = self.series
        h = np.array([abs(predictions(v,t)[SEVEN.index("huber")]-v[t,0]) for t in range(108,len(v))])
        for j, (r, old) in enumerate(zip(rows, prior, strict=True)):
            for key in ("year", "original", "refreshed"):
                self.assertEqual(r[key], old[key])
            keep = np.arange(len(h))//12 != j
            self.assertEqual(keep.sum(), 504)
            self.assertAlmostEqual(float(r["huber_mae"]), h[~keep].mean())
            self.assertAlmostEqual(float(r["huber_without"]), h[keep].mean())
            for p in ("original", "refreshed"):
                maes = np.array([float(a[p+"_mae"]) for a in prior])
                self.assertAlmostEqual(float(r[p+"_mae"]), maes[j])
                without = np.delete(maes,j).mean()
                self.assertAlmostEqual(float(r[p+"_without"]), without)
                self.assertAlmostEqual(float(r[p+"_minus_huber_without"]), without-h[keep].mean())
            self.assertAlmostEqual(float(r["refreshed_minus_original_without"]),
                                   float(r["refreshed_without"])-float(r["original_without"]))
        self.assertEqual([r["year"] for r in rows if float(r["original_minus_huber_without"])<0],["2009"])
        self.assertEqual([r["year"] for r in rows if float(r["refreshed_minus_huber_without"])<0],["1982","2009"])
        self.assertTrue(all(float(r["refreshed_minus_original_without"]) < 0 for r in rows))
        event = next(r for r in rows if r["year"]=="2009")
        self.assertEqual((event["original"], event["refreshed"]), ("mean12", "mean12"))
        self.assertAlmostEqual(float(event["refreshed_mae"])-float(event["huber_mae"]), .49519899)

    def test_common_switches_leave_the_gap_unchanged(self):
        baseline = np.mean([float(r["gap"]) for r in self.planned.values()])
        changes = [r for r in self.deletions if "1" in (r["changed_original"], r["changed_refreshed"])]
        common = [r for r in changes if abs(float(r["gap"])-baseline)<1e-10]
        self.assertEqual((len(changes), len(common)), (79, 13))
        for r in common:
            old = self.planned[int(r["year"])]
            self.assertEqual(old["original"], old["refreshed"])
            self.assertEqual(r["original"], r["refreshed"])
            self.assertNotEqual(r["original"], old["original"])
