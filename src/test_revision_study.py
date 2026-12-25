"""Check the timing, revision and validation window experiments."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from revision_study import (Replay, JANUARIES, evaluate_pair, policies, calendar)
from study_data import FOLDER, panels, levels, reports
from robust import predictions, candidates, snapshot


def saved(name):
    with (FOLDER/"diagnostics"/(name+".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class RevisionDiagnostics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = panels()[0]
        cls.a = cls.panel.values
        cls.replay = Replay(cls.a)

    def test_decision_cutoffs(self):
        # Compare the cached fits to the actual decision snapshot, including
        # the newest validation target, where only the second lag-one value exists.
        for d in JANUARIES:
            h = snapshot(self.a,d)
            i, age = np.indices(self.a.shape)
            changed = Replay(np.where(i+age >= d, 1e12, self.a))
            for tr in ("frozen", "updated", "monthly"):
                for mode in ("origin", "label", "updated"):
                    np.testing.assert_array_equal(self.replay.errors(d,24,tr,mode),
                                                  changed.errors(d,24,tr,mode))
            for j in (d-24,d-2,d-1):
                for tr, inputs in (("updated","updated"),("updated","origin"),("frozen","updated")):
                    direct = candidates(h if tr=="updated" else snapshot(h,j), j, tr=="updated",
                                        query_history=h if inputs=="updated" else snapshot(h,j))
                    np.testing.assert_allclose(self.replay.predict(j,d,tr,inputs),direct[:7],atol=1e-12)
            np.testing.assert_array_equal(self.replay.predict(d-1,d,"updated","label"),
                                          self.replay.predict(d-1,d,"updated","updated"))

    def test_no_revisions_and_training_only(self):
        a = np.repeat(self.a[:,:1],3,axis=1)
        replay = Replay(a)
        for d in (108,204):
            target = replay.errors(d,24,"frozen","origin")
            for tr, inputs in (("updated","updated"),("monthly","origin"),("frozen","label")):
                np.testing.assert_array_equal(target,replay.errors(d,24,tr,inputs))
        # The four non-fitted rules do not use changes to training predictors.
        baseline = self.replay.validation("frozen","origin")
        updated = self.replay.validation("updated","origin")
        np.testing.assert_array_equal(baseline[:,:,[0,1,4,5]],updated[:,:,[0,1,4,5]])
        self.assertGreater(abs(updated-baseline).max(),0)

    def test_mechanisms_and_ensembles(self):
        rows, decisions, forecasts = policies(self.panel,self.replay)
        by_policy = {r['policy']:r for r in rows}
        self.assertEqual([by_policy[k]["switches"] for k in ("training","inputs","joint")],[1,3,3])
        self.assertAlmostEqual(by_policy["joint"]["gap"],-0.007490237284)
        self.assertAlmostEqual(by_policy["monthly"]["mae"],0.366619211862)
        self.assertEqual([r["selected"] for r in decisions if r["policy"]=="inputs"],
                         [r["selected"] for r in decisions if r["policy"]=="joint"])
        self.assertEqual(by_policy["joint"]["switch_months"],36)
        self.assertAlmostEqual(.25*by_policy["joint"]["conditional_gap"], by_policy["joint"]["gap"])
        self.assertAlmostEqual(next(r["mae"] for r in forecasts if r["method"]=="cross_median"),
                               .35318932495)

    def test_annual_records_recover_the_planned_study(self):
        # Link the new timing variants back to the published decisions in all six panels.
        with (FOLDER/"decisions.csv").open(encoding="utf-8", newline="") as f:
            earlier = [r for r in csv.DictReader(f) if r["case"] == "seven"]
        def key(r):
            return r["series"], r["start"], r["year"]
        self.assertEqual(len(earlier), 72)
        for variant, field in (("original", "original"), ("joint", "refreshed")):
            rows = {key(r): r for r in saved("choices") if r["policy"] == variant}
            self.assertEqual(set(rows), {key(r) for r in earlier})
            for r in earlier:
                record = rows[key(r)]
                self.assertEqual(record["selected"], r[field])
                self.assertEqual(record["runner_up"], r[field+"_second"])
                for col in ("mae", "margin"):
                    self.assertAlmostEqual(float(record[col]), float(r[field+"_"+col]), places=8)

    def test_calendar_locks_and_exposure(self):
        grid = calendar(self.replay)
        self.assertEqual(len({(r['window'],r['anchor']) for r in grid}),300)
        self.assertEqual([sum(np.sign(r["gap"])==s for r in grid) for s in (-1,1,0)],[120,179,1])
        for r in grid:
            self.assertEqual(r["locks"],12 if r["anchor"]==1 else 13)
            self.assertLessEqual(r["affected"],144)
        # Directly rescore partial boundary locks, independent of the grid slicing.
        for window, anchor in ((36,2),(12,12),(24,1)):
            row = next(r for r in grid if (r["window"],r["anchor"])==(window,anchor))
            pairs = []
            for t in range(108,252):
                d = t-((t-anchor+1)%12)
                pair = []
                for training, inputs in (("frozen","origin"),("updated","updated")):
                    errors = self.replay.errors(d,window,training,inputs)
                    pred = self.replay.predict(t,t,"frozen","origin")[errors.mean(0).argmin()]
                    pair.append(abs(pred-self.a[t,0]))
                pairs.append(pair)
            np.testing.assert_allclose(np.mean(pairs,axis=0), [row['original_mae'],row['refreshed_mae']])

    def test_full_replay_against_optimized_mask(self):
        rows = saved("observations")
        self.assertEqual(len(rows),155)
        self.assertEqual(sum(int(r['rerun_sign_change']) for r in rows),8)
        self.assertEqual(sum(int(r['rerun_sign_change'])*int(r['flagged_local']) for r in rows),2)
        # A reversal, a local-only reversal, and a boundary observation.
        for m in (177,179,237):
            a = self.a.copy()
            a[m,2] = a[m,1]
            fits = np.array([predictions(a,i)[:7] for i in range(84,252)])
            errors = []
            for d in JANUARIES:
                original = fits[d-108:d-84]
                updated = np.array([predictions(a,i,d)[:7] for i in range(d-24,d)])
                errors.append(abs(np.stack((original,updated))-a[d-24:d,:1]))
            loss = np.array(errors).transpose(1,0,2,3)
            r = next(r for r in rows if r["observation"]==self.panel.month(m))
            for pred,field in ((fits[24:], "rerun_gap_pp"),
                               (self.replay.operational(), "fixed_deployment_gap_pp")):
                _, _, gap = evaluate_pair(loss, pred, a[108:,0])
                self.assertAlmostEqual(gap,float(r[field]),places=9)

    def test_source_guide_contract(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)/"copy.txt"
            original = FOLDER/"g17_levels.txt"
            p.write_text("\n".join(reversed(original.read_text().splitlines())))
            self.assertEqual(levels(p),levels(original))
            original = FOLDER/"g17_dates.csv"
            p.write_text(original.read_text().replace("1992-01-17","1992-01-16"))
            self.assertEqual(reports(p)[1992*12],"1992-01-16")
