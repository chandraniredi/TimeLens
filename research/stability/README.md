# How stable is the choice, and what does a switch cost?

A revised observation can move a model from second place to first on a validation set. That only matters for forecast accuracy if the two models make different errors afterward. TimeLens measures both outcomes.

The [evaluation plan](../PLAN.md) specified counting how often a winner changes when one validation score is omitted. This exploratory analysis measures how those changes affect subsequent errors. It also compares different candidate sets, validation windows and fixed benchmarks. The planned study and the [longer replay](../history/README.md) both include 1992–2003, so they share outcomes.

[Tables](TABLES.md) · [Code](../../src/stability.py) · [Checks](../../src/test_stability.py) · [Input and output verification](../../REPRODUCING.md#selection-stability)

## A single validation score

In the planned experiment with training from 1983, each January decision ranks seven models using 24 historical forecasts. Original validation uses the predictors available when each forecast would have been made. Refreshed validation uses the latest of the first three estimates available at that January decision. Training labels and scoring targets stay at their first estimates. Each selected rule is refitted monthly, using the same operational history under either policy.

The outcome is refreshed minus original mean absolute error (MAE), in percentage points of monthly US industrial production growth. A negative gap favors refreshing.

| Change to the 1992–2003 study | Forward targets | Gap |
|---|---:|---:|
| Planned 24-month validation in all years | 144 | −0.00749 |
| Drop January 1998 from the January 2000 validation score only | 144 | +0.00175 |
| Use 23 months at all 12 decisions | 144 | +0.00688 |
| Keep the planned choices and exclude 2000 from scoring | 132 | +0.00191 |

The second row changes **one decision**. Both policies omit the January 1998 error for every candidate from the January 2000 ranking. The observation remains available for later training. Every candidate prediction and the eleven other annual choices stay fixed. Both procedures now pick the trailing mean in 2000. The original MAE remains 0.37045 and the refreshed MAE rises from 0.36296 to 0.37220.

**Why the ranking flipped.** Under refreshed validation, AR(1) had an absolute error of 0.22295 pp in January 1998. The trailing mean missed by 0.40261. That one month gave AR(1) an advantage of 0.17966 in the sum of absolute errors, larger than its 0.04914 advantage across all 24 months. Dropping the first month put the mean ahead. The validation lead of 0.00198 over Huber, the runner-up, is a separate comparison. [All seven scores](trace.csv).

**Why the overall sign flipped.** In 2000 AR(1) beat the trailing mean on forward MAE by 0.11089. Replacing AR(1) with the mean increases the twelve-year gap by 0.11089 / 12, about 0.00924. Each year has twelve forecasts. The sign change says little about the practical importance of such a small difference.

**How unusual was this example?** Of the twelve ways to drop the oldest month from just one annual ranking, only the January 2000 change reversed the sign. Allowing any of 24 months to be omitted in any of 12 rankings gives [288 single-score omissions](omissions.csv).

| Effect of one omission | Count |
|---|---:|
| Both winners unchanged | 209 |
| Both selectors switched from the same rule to the same replacement | 13 |
| Gap changed in size but retained its sign | 58 |
| Gap reversed sign | 8 |

In total, 79 omissions changed at least one winner and 66 changed the gap. Seven reversals involved the 2000 decision. The eighth occurred when August 2001 was removed from the January 2003 ranking. One month can contribute a score to two rankings. The [overlap check](../overlap.md) removes each date from every ranking that uses it and also examines partial reductions in weight.

The longer replay starts training in 1973. In that replay the refreshed choice in January 2000 was Huber. The AR(1) example belongs to the primary study.

## Three ways a winner can change

The [January record](january.csv) contains both choices for each of 25 validation window lengths, each year and each pool. The following rows compare one design choice at a time in the continuous history. Training starts in 1973 and scoring covers 1982–2024.

| Variable changed | Held fixed | Changed winners |
|---|---|---:|
| Historical predictors | Seven rules, 24 months | 11 / 43 |
| Four to seven rules | Original history, 24 months | 32 / 43 |
| Four to seven rules | Refreshed history, 24 months | 33 / 43 |
| One extra month of validation | Seven rules, original history | 164 / 1,032 |
| One extra month of validation | Seven rules, refreshed history | 146 / 1,032 |

The last two counts compare adjacent window lengths within each year, from 12 versus 13 months through 35 versus 36 months. Their denominator is 43 × 24. These comparisons reuse most of their data. The changes also differ in size, so the table cannot rank the intrinsic importance of each factor.

The [candidate sets](pools.csv) all include persistence, the two-month mean, AR(1) and Ridge. The eight sets cover every combination of the trailing 12-month mean, trailing 12-month median and Huber added to those four rules. All six sets containing a 12-month summary favored refreshing in the longer history. With only the median added, the sign was positive in 1992–2003 and negative in 1982–2024. This comparison cannot isolate the cause of the pattern.

In 1991 both four-rule selectors chose AR(1). With seven candidates the original selector switched to the trailing mean while the refreshed selector retained AR(1). Refreshing avoided a worse choice introduced by the expanded pool. It tied the four-rule forecasts that year.

## When is selecting a model worth the effort?

In each history, the study compares the original and refreshed selectors against two [fixed rules](benchmarks.csv). Huber refits its coefficients every month. The expanding median uses first estimates from the third month of the history through the prior month. It is different from the pool’s trailing median of the latest 12 eligible estimates.

In the continuous history, fixed Huber scored **0.49634** and the expanding median **0.49847**. Across the 25 January windows the best seven-rule original score was **0.49661** at 20 months and the best refreshed score **0.49884** at 24 months. Neither beat Huber. The closest margin was only 0.00027 points. Huber was identified in hindsight. The primary history also gives a counterexample, with refreshed selection at 30 months scoring 0.35262 against Huber’s 0.35264.

The comparison across 25 window lengths covers the four- and seven-rule pools. The 24-month January setting also allows a comparison of [all eight pools](TABLES.md#comparing-all-eight-pools-with-huber). Adding only the trailing median to the core four yielded a refreshed MAE of 0.49633248 against 0.49633871 for Huber. The difference of −0.00000623 points is a near tie. Extra digits distinguish the ranking and imply no comparable accuracy in the underlying production measurements.

Varying the annual decision month as well gives 300 [schedules](schedules.csv) per history. Each retains exactly the same forward months, including partial annual blocks at the edges. Across the long history changing from four to seven rules reversed the sign of the refresh gap in 131 schedules. Seven-rule refreshing lowered MAE in 226. Among those, 176 lost to both fixed benchmarks, 34 beat only the median and 16 beat both. Omitting 1991 and 2000 from scoring still left 206 schedules favoring refresh.

Annual selection offered little advantage over Huber in this history. Its value in another setting remains uncertain because Huber was identified retrospectively and the study set no threshold for a practically meaningful gain. The 300 schedules reuse the same outcomes. These counts measure sensitivity to design choices and cannot estimate the chance of a future gain.

## When both selectors agree

In the continuous replay, both seven-rule selectors chose the trailing 12-month mean in January 2009. Its forward MAE was 1.01533 pp, compared with 0.52014 for Huber. That year contributed zero to the gap between selectors and **+0.01152 pp** to each selector’s 43-year excess MAE over Huber. Each year has equal weight, so the contribution is 0.49520 / 43.

| Scoring period | Months | Original | Refreshed | Huber | Refreshed − original | Refreshed − Huber |
|---|---:|---:|---:|---:|---:|---:|
| 1982–2024 | 516 | 0.50631 | 0.49884 | 0.49634 | −0.00747 | +0.00250 |
| Same years except 2009 | 504 | 0.49419 | 0.48654 | 0.49577 | −0.00765 | −0.00923 |

All error columns use percentage points. Differences are calculated before rounding. The main result keeps 2009. Exclusions remove only the year's twelve losses from scoring. Every forecast, selection and later use of that year's data stays fixed.

Across [all 43 exclusions](TABLES.md#what-if-the-selectors-agree), refreshed selection always beat original selection. It beat Huber only when 1982 or 2009 was omitted. Original selection beat Huber only when 2009 was omitted. That distinction matters because any error the selectors share cancels in their difference.

The five-rule exception emerged from comparing all eight candidate sets. The 2009 example was selected after examining all 43 exclusions. Both findings are exploratory. The [calculation](../../src/stability.py) reproduces the [yearly comparisons](yearly.csv) from the operational forecasts.
