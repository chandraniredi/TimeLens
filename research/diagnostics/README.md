# What changes a forecasting decision?

**Exploratory supplement · 19 December 2026**

For 1992–2003 US industrial production, updating the inputs to historical
validation forecasts reproduced all three changes in the annual winner.
Updating only the training rows changed one choice in a different year.
These tests use the same outcomes as the [primary comparison](../README.md).
The [evaluation plan](../PLAN.md) identifies the comparisons specified
before scoring.

[Generated tables](TABLES.md) · [Annual selections](choices.csv) · [Python replay](../../src/revision_study.py) · [Tests](../../src/test_revision_study.py) · [Checksums](evidence.sha256)

## How the comparison works

Each January, the rule with the lowest mean absolute error over the past
24 months is selected from seven candidates for the next twelve forecasts.
The regression coefficients update monthly. Each validation fit uses
training labels from before the target month, even when a later release
supplies its predictors. The original procedure preserves predictors as
they appeared at each historical forecast date. The refreshed procedure
uses updates available by January, capped at the third estimate. All
training labels and evaluation targets are first estimates.

The gap is a policy's forward mean absolute error (MAE) minus that of the
original selector. A negative gap favors the alternative. Each history
has 144 targets. We report industrial production in percentage points (pp)
of monthly growth and payrolls in thousands of jobs. The five production
histories share underlying series or dates, so results are shown separately.

## Training rows and validation inputs

For a forecast of month *t* reconstructed at a January decision, the
**training predictors** enter rows whose outcomes were known before *t*.
The **validation inputs** are the values fed to the fitted model to predict
*t*, including the observations used by trailing summaries. Either set can
be updated independently. All rows below use the same operational forecasts
for each rule and month.

| Total production, 1992–2003 | Training predictors | Validation inputs | Years changed vs original | MAE gap (pp) |
|---|---|---|---|---:|
| Original | At each row's origin | At forecast origin | None | 0.00000 |
| Training only | By January | At forecast origin | 2003 | −0.00442 |
| Inputs only | At each row's origin | By January | 1993, 1999, 2000 | −0.00749 |
| Joint refresh | By January | By January | 1993, 1999, 2000 | −0.00749 |
| Earlier cutoff | At each row's origin | At first target release | 1993, 1994, 1999 | +0.00273 |
| Earlier cutoff with training refresh | By January | At first target release | 1993, 1994, 1999 | +0.00273 |

Refreshing only validation inputs reproduced every joint winner in this
history. Updating only training predictors switched the 2003 choice from
the two-month mean to Ridge. This switch disappeared under joint refresh.
The sum of the isolated gaps is −0.01191 pp. The joint gap is
−0.00749 pp, a difference of **+0.00442 pp**. This interaction arises
because a change in validation error affects the deployed rule only
when it changes which candidate ranks first.

Across the five production histories, refreshing validation inputs alone
selected the same winner as refreshing both sets of predictors in 57 of
60 annual comparisons. These included all 16 decisions in which the joint
update changed the winner. The three exceptions arose when updating
validation inputs alone caused additional switches.
These are descriptive counts across related series.

**Monthly refitting with updated training data.** A forecaster can also rebuild training rows
from information available at each individual fit, keep the validation
input at its forecast date and deploy with the same monthly updates.
MAE was 0.36662 pp, compared with 0.37045 original and 0.36296 jointly
refreshed. This policy can change the forecast even when the rule stays
the same. The [mechanism results](mechanisms.csv) also give the gap if its
winners use the original operational forecasts in `fixed_deploy_gap`.

## From near ties to subsequent loss

In January 2000 the refreshed AR(1) beat Huber by **0.00198 pp** on
validation. It lost the lead in seven of 24 single-score deletions.
The original winner was the 12-month mean. That year AR(1) reduced MAE
by **0.11089 pp** relative to the mean. In 1999 the refreshed AR(1) led
Huber by **0.00500 pp** and increased MAE by **0.03029 pp** relative
to the original winner. A small margin says little about the scale or
direction of the error difference over the next twelve forecasts.

Only 36 of the 144 targets had different selected rules. In these 36 months
refreshing improved 23 forecasts and worsened 13, for a mean gap of
−0.02996 pp. Multiplying by 36/144 recovers the overall −0.00749 pp.
The other 108 comparisons tied by construction. See the
[decision margins](../decisions.csv) and [annual losses](choices.csv).

## Could a fixed forecast do better?

[Benchmarks](benchmarks.csv) include each individual rule, an expanding
mean of first estimates from the third month of the history through the
last available label, and the arithmetic mean and median of the seven
contemporaneous forecasts. These combinations require no annual winner.
The 12-month median instead uses the last twelve observations.

In early total production, the median of seven had MAE 0.35319 pp, below
the refreshed selector's 0.36296 pp. Its worst absolute error was higher,
1.83457 versus 1.53275 pp. Huber alone scored 0.35264 pp. Both combinations
beat both selectors on mining as well, but lost to both on later total
production, manufacturing, utilities and payrolls. The combinations were
evaluated after the primary results were known.
Their relative performance depends on the series and the loss measure.

## How much does the validation calendar matter?

The [calendar grid](calendar.csv) crosses validation lengths from 12 to
36 months with all twelve annual decision months for 1992–2003 total
production. All 300 cells retain the same targets. January has twelve full
decisions. Other start months require thirteen decisions, with only the
in-range targets scored at each end. The column `affected` counts months
assigned different rules.

Among the 25 January windows, 13 favored refreshing, 11 favored original
validation and one tied. Across all 300 schedules, the counts were 120,
179 and one. The 23-, 24-, 25- and 26-month January gaps were +0.00688,
−0.00749, −0.00736 and +0.00044 pp. The grid measures dependence on design
choices. The cells share training rows and outcomes, so counting them
cannot establish a probability of improvement. The 24-month January
comparison remains primary.

## One use versus one observation

The preceding month's second estimate arrives with the first target release.
Its third estimate arrives one publication later. Moving the input cutoff
back to the target release changes only that newest lag for 23 of each
January's 24 validation forecasts. The last forecast already uses its
second estimate. This timing difference motivates two distinct checks.

* **One use.** Each trial replaces the third estimate with the second
  in a single refreshed validation forecast for all seven candidates.
  Every fit and all other predictions stay fixed. Five of
  [276 substitutions](local.csv) reversed the overall sign. All five
  changed the refreshed January 2000 winner.
* **One observation.** Those 276 uses refer to 155 distinct growth months
  from December 1989 to October 2002. Each trial starts from the original
  archive and caps one month's growth at the second estimate everywhere
  its third estimate would enter either history. The replay recalculates
  training rows, validation inputs, rankings and operational forecasts.
  Raw index levels and first-estimate labels stay fixed.

Across the [155 observations](observations.csv), 29 changed a choice and
eight reversed the overall sign. All eight switched the refreshed 2000
winner from AR(1) to the 12-month mean. October 1997 also changed the
original 1999 winner. The same eight reversed the sign when only selection
changed and operational forecasts stayed fixed. Just **April 1998
and July 1999** appeared in both the single-use and full-replay reversals.
Observation dates precede their lag-one forecast dates by one month.

These checks measure sensitivity to withholding particular revisions in
this archive. A change to one use need not reproduce the effect of changing
an observation everywhere. Neither count estimates the frequency of errors
in the source data.

## Reproduce

From the repository root, `python verify.py` regenerates
the six CSVs in `reproduced/research/diagnostics/`, compares each field
with the reference and checks the Markdown tables against the saved CSVs.
The [offline explorer](../../docs/TimeLens.html) embeds all six tables.
**Sensitivity** shows the calendar. **Model selection** compares update
policies and fixed forecasts for each available series.
