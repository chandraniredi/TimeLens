"""Measure how the weight of one validation score affects overlapping January rankings."""
from itertools import pairwise

import numpy as np

from robust import CASES, SEVEN, january, predictions
from study_data import FOLDER, START, levels, production, reports


class Overlap:
    """Fit the planned panel once. Trials only change the validation rankings."""

    def __init__(self):
        panel = production(levels(FOLDER/"g17_levels.txt"), reports(FOLDER/"g17_dates.csv"),
                           "b50001", 1983)
        v = panel.values
        self.years = range(panel.start + START//12, panel.start + len(v)//12)
        self.uses = {}
        blocks = []
        for i, d in enumerate(range(START, len(v), 12)):
            _, raw = january(v, d, CASES[:1])
            blocks.append(abs(raw[:, :, :len(SEVEN)] - v[d-24:d, 0, None, None]))
            for j, t in enumerate(range(d-24, d)):
                self.uses.setdefault(panel.month(t), []).append((i, j))
        self.loss = np.stack(blocks)  # decision, month, policy, rule
        forward = np.stack([predictions(v, t)[:len(SEVEN)] for t in range(START, len(v))])
        self.annual = abs(forward - v[START:, :1]).reshape(-1, 12, len(SEVEN)).mean(1)
        self.baseline = self.loss.sum(1).argmin(-1)

    def trial(self, month, reduction, year=None):
        """Apply the same fractional reduction to every rule under both policies."""
        if not 0 <= reduction <= 1:
            raise ValueError("Reduction must be between zero and one")
        uses = [(i, j) for i, j in self.uses[month] if year is None or self.years[i] == year]
        if not uses:
            raise ValueError("Month outside the selected ranking")
        choices = self.baseline.copy()
        for i, j in uses:
            block = self.loss[i].copy()
            block[j] *= 1 - reduction
            choices[i] = block.sum(0).argmin(-1)
        errors = np.take_along_axis(self.annual, choices, axis=1)
        return choices, (errors[:, 1] - errors[:, 0]).mean()

    def reversals(self, month):
        """Open intervals with a positive gap. Ignore isolated ties at crossings."""
        # Each score sum S becomes S - r*L. The weight denominator is common.
        a, b = np.triu_indices(len(SEVEN), 1)
        cuts = {0., 1.}
        for i, j in self.uses[month]:
            totals, losses = self.loss[i].sum(0), self.loss[i, j]
            ds, dl = totals[:, a] - totals[:, b], losses[:, a] - losses[:, b]
            mask = dl != 0
            cuts.update(r for r in ds[mask]/dl[mask] if 0 < r < 1)
        # Merge adjacent intervals when only losing rules exchange ranks.
        previous = None
        for lo, hi in pairwise(sorted(cuts)):
            choices, gap = self.trial(month, (lo+hi)/2)
            if previous is not None and not np.array_equal(previous, choices):
                yield start, lo, last_gap
                previous = None
            if gap > 0 and previous is None:
                previous, start, last_gap = choices, lo, gap
        if previous is not None:
            yield start, 1., last_gap


if __name__ == "__main__":
    study = Overlap()
    for label, reduction, year in [("Neither", 0, None), ("1999", 1, 1999),
                                   ("2000", 1, 2000), ("Both", 1, None)]:
        choices, gap = study.trial("1998-01", reduction, year)
        winners = [SEVEN[choices[study.years.index(y), 1]] for y in (1999, 2000)]
        print(f"Omit January 1998 from {label:7}  {winners[0]:8}  {winners[1]:8}  {gap:+.5f} pp")
    single = [study.trial(m, 1, study.years[i])[1] for m in study.uses for i, _ in study.uses[m]]
    full = [m for m in study.uses if study.trial(m, 1)[1] > 0]
    partial = [m for m in study.uses if any(study.reversals(m))]
    print("Single-use reversals", sum(g > 0 for g in single), "of", len(single))
    print("Full omission reversals", len(full), "of", len(study.uses), full)
    print("Reversals within open intervals", len(partial), "of", len(study.uses), partial)
    for lo, hi, gap in study.reversals("1998-07"):
        print(f"July 1998 reduction from {lo:.2%} to {hi:.2%} (endpoints excluded), gap {gap:+.5f} pp")
