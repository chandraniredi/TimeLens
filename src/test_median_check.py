"""Check the two forms of the trailing median against the archived releases."""
import unittest
from statistics import median

from audit import cutoff
from extended_audit import archive, START, STOP
from median_check import comparison, median12, summarize
from models import History
from reference import table_data


class MedianCheck(unittest.TestCase):
    def test_as_of_inputs(self):
        data, table = archive(), table_data()
        for start in range(START, STOP, 12):
            decision = History(data, cutoff(data, start))
            for t in range(start-24, start+12):
                original = History(data, cutoff(data, t))
                self.assertEqual(median12(original, t, "first"), median(table[t-12:t, 0]))
                for at, history in ((t, original), (start, decision)):
                    if at < t:
                        continue
                    # Month j has min(3, at-j) releases at the audited cutoff.
                    values = [table[j, min(3, at-j)-1] for j in range(t-12, t)]
                    self.assertEqual(median12(history, t, "latest"), median(values))

    def test_disagreements_and_forward_errors(self):
        rows = comparison(archive())
        results = {case: (years, n, gap) for case, years, n, gap in summarize(rows)}
        self.assertEqual(len(rows), 36)
        self.assertEqual(results["original_pool"][0], ["2013", "2014", "2016", "2018", "2020", "2024"])
        self.assertEqual(results["first"][:2], (["2024"], 23))
        self.assertEqual(results["latest"][:2], (["2014", "2023", "2024"], 20))
        self.assertAlmostEqual(results["first"][2], 1.8125)
        self.assertAlmostEqual(results["latest"][2], -4.729166666666667)
        for row in rows:
            if row["year"] == "2020" and row["case"] != "original_pool":
                self.assertEqual((row["original"], row["refreshed"]), ("median12", "median12"))
