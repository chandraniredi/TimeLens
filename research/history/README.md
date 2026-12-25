# Does the result survive a longer history?

In the 43 January decisions from 1982 through 2024, refreshing the historical inputs changed the seven-rule winner **11 times**. Seven changes helped and four hurt. The average error fell by **0.00747 percentage points** of monthly US industrial production growth. With the original four candidates, it rose by **0.00695 points**.

This exploratory comparison uses 516 monthly first estimates. The gap is refreshed minus original mean absolute error (MAE), in percentage points (pp). Negative values favor refreshing. The [primary comparison](../README.md) covers 1992–2003 with a different training start. Its outcomes are part of this longer history.

[Generated tables](TABLES.md) · [Yearly choices](continuous_annual.csv) · [Scoring omissions](omissions.csv) · [Fixed methods](benchmarks.csv) · [Rounding runs](precision.csv)

## Two decisions explain the net gain

In 1991, refreshing moved the choice from the trailing mean to AR(1). That reduced the year's MAE by 0.23930 points. In 2000 the move from the trailing mean to Huber saved 0.09642 points. Each annual decision governs twelve monthly forecasts.

The two improvements together exceed the net gain. Holding predictions fixed and removing **both** years from scoring changes the gap to +0.00035 points. This is the only sign reversal among the 903 pairs. None of the 43 single omissions reverses it. These are influence checks on a single sequence of outcomes. The omissions share most of their observations.

The years 1982–2003 account for 96.2% of the net reduction, calculated as the signed sum of those annual gaps divided by the signed sum over all 43 years. The seven-rule choices differed in only two of the next 21 years, 2010 and 2014. Most later years contribute zero because both procedures deploy the same rule.

## Changing the start of training

The [continuous replay](../../src/long_history.py) starts in January 1973 and retains its expanding training sample across scoring periods. The [restart comparison](restart_annual.csv) begins a new expanding training sample nine years before each of four scoring periods. The first period is identical by construction. Restarting in 1983 recovers the planned 1992–2003 comparison. The 2000 refreshed choice is AR(1) with that start and Huber with the longer history.

The clearest example occurs in 2004–2012. With seven rules, a 1995 start gives a gap of −0.02039 points. Keeping the older data shrinks it to −0.00037. With four rules, the corresponding gaps are −0.01535 and +0.01223. A longer training history changes the validation rankings and can also change fitted deployment forecasts. Within each comparison, both procedures use the same operational forecast for a given rule and month.

Every January, immediately after the December observation's first release, both procedures rank candidates over the preceding 24 forecast months. Original histories use inputs available at each historical forecast date. Refreshed histories update predictors using releases available by the January decision, capped at the third estimate. First-estimate labels are fixed within each history. Both refit monthly and score the following twelve forecasts against first estimates. See [model definitions](../../src/robust.py) and [all periods](periods.csv).

## Was annual selection useful?

Over 516 targets the original selector scored 0.50631 and the refreshed selector 0.49884. Keeping Huber as the rule throughout scored 0.49634, with a smaller worst absolute error than either selector. AR(1) had the smallest median and worst absolute errors among the methods compared. Fixed rules can still refit their coefficients monthly. The fixed benchmarks were identified in hindsight. A single maximum describes the most extreme observed miss and provides little evidence about future tail risk.

## Input provenance and reconstruction

The historical replication extract contains Federal Reserve G.17 [seasonally adjusted levels](https://www.federalreserve.gov/releases/g17/Current/ipdisk/revh_sa.txt) for total production (`b50001.s`), years 1972–1981, at ages `init`, `rev1`, `rev2` and `rev3`. The [40 additional rows](early_levels.txt) precede the [original extract](../g17_levels.txt). The [121 added report dates](early_dates.csv) cover January 1973 through January 1983 on the [release calendar](https://www.federalreserve.gov/releases/g17/release_dates.htm). The [existing dates](../g17_dates.csv) run from February 1983 through March 2025. The source can change and the [manifest](evidence.sha256) identifies the snapshot used here.

For each month at release age 0, 1 or 2, the denominator is the preceding month’s level one release age later. Monthly growth equals 100 times the ratio of the levels minus 100. Both levels come from the same report. December 1972 supplies the first denominator. This yields 624 monthly growth observations with three estimates each. Tests check exact agreement with both shorter total-production panels. The dates establish publication order at monthly frequency. See the [source audit](../SOURCES.md) for the limits of reconstructed growth rates.

## Rounding sensitivity

The [simulation](../../src/precision.py) holds the training start at 1973 and uses seven rules. It adds independent uniform offsets between −0.05 and +0.05 index points to 887 used level cells on a one-decimal grid through December 1991. The unused December 1972 initial level stays fixed. Each perturbed level is reused in every ratio that involves it. The run uses 512 draws and NumPy's default random generator with seed 20261219.

Each synthetic history produces its own growth rates, training samples, validation labels, choices and forecasts. Each set of forecasts receives two scores, one against the archived first estimates and one against the simulated first estimates. The 1991 disagreement disappeared in 96 runs. The 2000 pair of choices held in all 512. All runs favored refreshing under both scoring definitions. Against the archived estimates, the [gap ranged from −0.00980 to −0.00002 pp](TABLES.md#rounding-sensitivity).

A value on this grid may have been exact. Actual rounding errors could be correlated across releases. This experiment tests one assumed perturbation model. The range describes the results of that model. It does not quantify sampling uncertainty or the probability of a future gain.

[Reproduce the analysis](../../REPRODUCING.md#long-history-and-rounding-checks) · [Return to TimeLens](../../README.md)
