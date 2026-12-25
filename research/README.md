# When does a different model choice matter?

**Chandra Niredi · TimeLens · Historical forecasting study · December 2026**

For US industrial production in 1992–2003, updating the predictors used
to rank forecasting models changed the winner in **3 of 12 years**. Mean
absolute error (MAE) fell from **0.37045 to 0.36296 percentage points** of
monthly growth over 144 forecasts. The gain in 2000 exceeded the net
improvement across all twelve years. Shortening the validation window
from 24 to 23 months reversed which procedure had lower error.

Using Huber regression throughout and refitting it monthly gave an MAE
of **0.35264 percentage points**, lower than both selection procedures.
Its role as a benchmark was chosen in hindsight.

[Evaluation plan](PLAN.md) · [Source audit](SOURCES.md) · [Results](TABLES.md) · [Offline explorer](../docs/TimeLens.html) ·
[Exploratory diagnostics](diagnostics/README.md) · [Full decision record](decisions.csv) · [Original payroll study](../REPORT.md)

## What changes in this experiment?

A researcher choosing a model in January has two ways to reconstruct past
forecasts. The **original** procedure keeps each input as it appeared at its
historical forecast date. The **refreshed** procedure uses updates available by
January, limited to the first three releases. It refreshes the historical
training predictors and validation inputs. First-estimate labels stay fixed.
This second procedure is possible in January, even though the rebuilt inputs
could have been unavailable to a forecaster in an earlier month.

Each procedure selects the lowest-MAE rule over the past 24 months and keeps
it for the next 12 forecasts. The candidates are persistence, a two-month
mean, AR(1), Ridge, a trailing 12-month mean and median, and Huber regression.
The two 12-month rules use the latest eligible estimates. Coefficients
are refitted monthly. Once selected, each model sees exactly the same operational data
under either procedure. When the procedures choose the same rule, their
forward errors match by construction.

The **MAE gap** is refreshed MAE minus original MAE over all months.
Negative values favor refreshing. For production, the unit is percentage
points (pp) of monthly growth. The [evaluation plan](PLAN.md) specified
the seven-rule comparison on 1992–2003 total production as the primary
test before production forecasts were scored. Payroll results informed
the design. The production study tests the same idea retrospectively on
a different series from an earlier period.

## Three years explain the primary result

The refreshed procedure chose AR(1) in all three years of disagreement.
The other nine years contributed zero to the gap.

| Year | Original choice | Refreshed choice | Annual MAE gap (pp) |
|---|---|---|---:|
| 1993 | Ridge | AR(1) | −0.00929 |
| 1999 | 12-month median | AR(1) | +0.03029 |
| 2000 | 12-month mean | AR(1) | −0.11089 |

**Post hoc influence check.** Keeping the forecasts fixed but omitting 2000
from scoring changes the full-sample gap from −0.00749 to +0.00191 percentage
points. Omitting any other year preserves the direction. [Every omission](TABLES.md#sensitivity-to-individual-years)
keeps the selected models and all later training observations fixed.

**Candidate sensitivity.** With only persistence, the two-month mean, AR(1)
and Ridge, the same period gives five disagreements and a gap of +0.00598
percentage points.
Expanding the pool therefore reduced disagreements from five to three
and reversed which procedure had the lower error.

## What caused the switches?

**Exploratory follow-up.** Each validation forecast depends on the training
rows used to fit a model and the inputs used to make that prediction.
The analysis varies these separately, keeping each rule's deployed forecasts fixed.

| Updated predictors | Changed years vs original | MAE gap (pp) |
|---|---|---:|
| Training only | 2003 | −0.00442 |
| Validation inputs only | 1993, 1999, 2000 | −0.00749 |
| Both through January | 1993, 1999, 2000 | −0.00749 |
| Training through January, inputs through the first target release | 1993, 1994, 1999 | +0.00273 |

Updating validation inputs alone reproduced all twelve joint choices.
Training updates changed the scores, but their isolated 2003 switch to
Ridge disappeared once the inputs changed as well. A separate policy
that refreshed training rows at every fit in validation and deployment
scored 0.36662 pp. The [diagnostic tables](diagnostics/TABLES.md) give
results for every series, including errors in months with different winners.

In January 2000, AR(1) beat the refreshed validation runner-up, Huber,
by 0.00198 pp. Using AR(1) instead of the original choice, the 12-month
mean, reduced MAE over the twelve months of 2000 by 0.11089 pp. Of the
36 months with different winners, refreshing helped in 23 and hurt in 13.
The other 108 months tied by construction.

**Sensitivity to one revision.** Each trial caps one monthly growth
observation at its second estimate everywhere it appears, then reruns
the decisions and forecasts. Eight of 155 such substitutions reversed
the overall comparison. All eight changed the refreshed 2000 winner
from AR(1) to the 12-month mean. [Changing one use of a revision](diagnostics/README.md#one-use-versus-one-observation)
gave a different set of influential observations.

**Sensitivity to timing.** Using 23 validation months gave +0.00688 pp
versus −0.00749 with the planned 24. Of [300 decision schedules](diagnostics/calendar.csv)
on these same outcomes, 120 favored refreshing, 179 favored original
validation and one tied. The schedules overlap heavily. These counts
describe the design's sensitivity and cannot predict future win rates.

## Payrolls reveal a different failure

In the 2013–2024 payroll replay with four rules, both January 2020 winners
led their respective runners-up by about 1,260 jobs in validation. The original selector chose
the two-month mean and the refreshed selector chose Ridge. The latter
extrapolated a loss of 106.9 million jobs in May. Its first-estimate target
was a gain of 2.509 million. This one forecast dominates the average penalty
of 622,800 jobs. Three checks isolate different mechanisms.

* **Ranking.** With 23 validation months both procedures chose Ridge in
  January 2020. The original winner's margin was about 11 jobs. The pooled
  gap fell to −2,850 jobs because both procedures incurred the same
  extreme error. Their MAEs each exceeded one million jobs.
* **Severity.** Bounding every prediction to the range of earlier training
  labels retained all 24 choices and reduced the gap to 23,074 jobs.
  Such a bound can also prevent forecasting a genuine new extreme.
* **Alternatives.** Huber limits the effect of large training residuals.
  It still extrapolated a loss of 10.8 million jobs in May. Its standalone
  payroll MAE was 486,804 jobs against 309,844 for the 12-month median
  using the latest eligible estimates. Both seven-rule policies chose the
  12-month mean in 2020. Across 2013–2024 the seven-rule gap was −4,097 jobs.

The definition of the additional median also matters. Adding a 12-month
median of first estimates to the four rules reduced disagreements from six
to one. Taking the latest eligible estimates instead gave three. The
respective gaps were +1,812.5 and approximately −4,729 jobs. Payrolls
were used for development.

### A separate test of genuine look-ahead

At each payroll forecast date, this check refits Ridge with all available
training revisions, keeping the original training scale, labels and forecast
inputs. In the newest training row, the most recent predictor has been
revised once. Its third estimate arrives together with the target. For the May 2020 forecast the
[May report](https://www.bls.gov/news.release/archives/empsit_05082020.pdf#page=8)
shows March at −881,000 jobs. The [June report](https://www.bls.gov/news.release/archives/empsit_06052020.pdf#page=8)
shows −1,373,000. Substituting that June value in May introduces information
from the future.

Across 144 origins, updating frozen training features with available data
reduced MAE by 32,324 jobs. Moving the remaining predictor to its future
release increased MAE by 76,906 jobs relative to the available version.
With bounded predictions that second change was only 229 jobs. The
[matched comparisons](TABLES.md#training-revisions-in-isolation) keep these
two interventions separate from annual policy selection.

## Can we improve on choosing one winner?

A planned secondary experiment removes one validation score at a time,
keeps the fits fixed and averages predictions from the resulting 24 winners.
A model winning 18 times receives 75% weight. This tests sensitivity to
a single score without treating the deletions as independent samples.

On early total production this reduced original MAE from 0.37045 to 0.36342
and refreshed MAE from 0.36296 to 0.35946. The original procedure's error
increased slightly on later manufacturing. In mining the averaged forecasts
reversed which policy had the lower MAE. The evidence supports showing
sensitivity alongside performance. It is too limited to recommend universal
averaging or a particular model.

### Combining forecasts without selecting a winner

Two [exploratory benchmarks](diagnostics/benchmarks.csv) combine all seven
predictions each month without choosing a winner. On early production,
the arithmetic mean scored 0.35862 pp and the median scored 0.35319 pp.
The median improved on the refreshed selector's MAE by 0.00977 pp, but
its worst error rose from 1.53275 to 1.83457 pp. Both combinations
outperformed both selectors on mining and lost to both on later total
production, manufacturing, utilities and payrolls. These comparisons
reuse the same outcomes. The study establishes no general preference
for selection or combination.

## Does the start of training matter?

An [exploratory extension](history/README.md) starts in 1973 and retains
the full training history across 43 decisions in 1982–2024. Over the primary scoring years,
1992–2003, that gives five switches and a gap of −0.00694 points. Restarting
training in 1983 recovers the original three switches and −0.00749 points.
In 2000, the longer history changes the refreshed choice from AR(1) to Huber.

Across all 43 years, the gap is −0.00747 points with seven candidates and
+0.00695 with four. Removing 1991 and 2000 together from scoring reverses
the seven-rule result. A fixed Huber rule has lower MAE than either selector.
The [long-history tables](history/TABLES.md) show every period, fixed benchmarks,
worst misses and rounding sensitivity. This analysis reuses earlier observations.

## How stable are individual decisions?

The plan specified counting how often omitting one validation score changed
a winner. The [exploratory follow-up](stability/README.md) traced the effect
on the full error gap. With training from 1983, removing January 1998 from the
January 2000 ranking left both policies choosing the trailing mean.
All 144 targets remain in the evaluation. The gap becomes +0.00175 points.
Eight of 288 single-score deletions reversed its sign.
[Omitting the same month everywhere](overlap.md) reversed the sign for
four of 156 dates. January 1998 appears in both 1999 and 2000 rankings,
and removing it from both leaves the gap negative.

In 1982–2024 with four or seven candidates, neither selector beat fixed
Huber at any of 25 January validation lengths. At 24 months, a pool of
the core four plus the trailing median narrowly favored refreshed selection
over Huber by 0.00000623 points. Both the benchmark and the
[2009 comparison](stability/README.md#when-both-selectors-agree) were chosen
retrospectively. The [tables](stability/TABLES.md) show all eight pools at
24 months and every single-year scoring exclusion for seven rules.

## Limits and prior work

The primary history contains only twelve annual decisions. Adjacent validation
windows overlap and fits share training observations. The sectors contribute to
the aggregate and share shocks. Only total production supports the full
earlier history. Pre-1992 training levels have lower precision. The study
uses reconstructed monthly growth rates and release order, without certainty
about intraday revisions. A 0.00749-point gap deserves caution at this scale.
There is no claim of an independent sample per month or a new learning algorithm.

[Robertson and Tallman (1998)](https://www.atlantafed.org/-/media/documents/research/publications/economic-review/1998/q4/vol83no4_robertson-tallman.pdf)
examined how data vintages affect measured forecast performance for
industrial production. [Stark and Croushore (2002)](https://www.sciencedirect.com/science/article/pii/S0164070402000629)
studied changes in lag selection and measured errors across vintages.
[Golinelli and Parigi (2008)](https://doi.org/10.1016/j.ijforecast.2008.05.001)
compared automatic indicator selection for GDP forecasts across data
vintages. They found similar first-release forecast errors across their
vintage choices. In TimeLens, the fixed candidate set in each comparison
allows the study to trace subsequent errors to a particular change of
winner, even when the aggregate difference is small.
[Koenig, Dolmas and Piger (2003)](https://jeremypiger.com/assets/files/KDP_2003_RESTAT.pdf)
study the information used to estimate real-time forecasting equations.
[Clements and Galvão (2013)](https://doi.org/10.1002/jae.2274) analyze vintage choice
in autoregressive forecasts.

TimeLens holds the target release and each rule's operational forecasts
fixed while varying the historical inputs used to select a rule. This
isolates how a change of winner affects subsequent errors within the
observed histories. The study sets no threshold for a practically
meaningful gain and does not establish which policy will perform better
on new observations.

## Reproduction and authorship

The [reproduction guide](../REPRODUCING.md) describes the full calculation.
A [second implementation](../src/test_transfer.py) reads the primary index
rows independently and checks 5,040 predictions and 24 annual choices.
Both calculations share the Federal Reserve archive. Numerical comparisons
allow small floating-point differences. The [tables](TABLES.md) include
median and worst errors, planned sensitivities and annual decision margins
for disagreements. The [decision file](decisions.csv) contains every margin.

The payroll and industrial production analyses were reproduced on Windows.
This research has not undergone formal peer review. The
[project README](../README.md) describes the author's contributions.
