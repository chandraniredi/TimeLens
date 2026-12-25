# Evaluation plan for model selection under data revisions

**Design recorded 18 December 2026.** The [payroll study](../REPORT.md) and
its [protocol](../PROTOCOL.md) informed this design. Payroll results were
already known, including the large 2020 error and the effects of changing the
median definition, validation window and forecast bounds. Payrolls therefore
serve as development evidence.

The Federal Reserve documentation and file structure had been examined for
coverage. No industrial production model scores had been calculated when
this plan was recorded. The study is a retrospective evaluation of historical
data. It was not independently registered.

## Primary question and decision

How much does updating historical predictors during model selection change
the mean absolute error (MAE) of the forecasts made over the following year?

Each January, two procedures rank the same seven rules on the previous
24 monthly forecasts. They differ in the estimates used to reconstruct
those forecasts.

* **Original validation** keeps the predictors available at each historical
  forecast date, both in training rows and in the input to the fitted model.
* **Refreshed validation** rebuilds both sets of predictors using the latest
  of the first three estimates available by the January decision. These
  updates could have arrived after the historical forecasts were due.

Both procedures keep the first estimate as the target and end each training
sample at the same month. Once a rule is selected, it receives the same
operational inputs under either procedure.

The **primary comparison** covers 144 monthly first estimates of total US
industrial production growth from January 1992 through December 2003. The
outcome is refreshed MAE minus original MAE, in percentage points of monthly
growth. A positive gap means refreshing increased error. Each procedure
selects one rule and places no bounds on its predictions. The design
specifies reporting the signed gap, including zero, with no significance
test, threshold for practical importance or choice among specifications
based on the results.

## Evidence and timing

| Series | History | Scoring period | Unit |
|---|---|---|---|
| Total industrial production, primary | 1983–2003 | 1992–2003 | Percentage points |
| Total production and three individual sectors, secondary | 2004–2024 | 2013–2024 | Percentage points |
| Nonfarm payroll change, development | 2004–2024 | 2013–2024 | Thousands of jobs |

The design specifies two possible production histories per series, each
starting in January and ending in December. Each run starts from scratch
with nine years of observations before the first scored January. The later
period includes the 2020 shock shared with payrolls. The earlier period has
no common scoring dates with payrolls, but its pre-1992 training levels have
lower precision. The [coverage audit](SOURCES.md) documents why the earlier
history is available only for total production. The study retains the
specified dates and reports unavailable histories separately.

The Federal Reserve's [G.17 revision file](https://www.federalreserve.gov/releases/g17/Current/ipdisk/revh_sa.txt)
provides seasonally adjusted levels for total production (B50001),
manufacturing (B00004), mining (G21) and utilities (G2211A2). The sectors
share shocks and contribute to the total, so their results remain separate.
The payroll analysis uses the [availability and correction rules](../data/SOURCES.md)
from the payroll study.

For month *i* and release age *a* equal to 0, 1 or 2, the
[same-publication formula](https://www.federalreserve.gov/releases/g17/revhist.htm)
gives monthly growth as `100 × (level[i,a] / level[i−1,a+1] − 1)`. The four
level columns are `init`, `rev1`, `rev2` and `rev3`. The denominator is one
month older and one revision further along, so both levels come from the
same report. December 1982 and December 2003 supply the starting denominators.
The calculations retain full floating-point precision. Rounding and rebasing
can make the reconstructed rates differ from published headlines.

G.17 eligibility follows publication order. The forecast for month *t*
comes immediately after the report introducing month *t−1*. The estimate
for month *i* at age *a* is eligible if `i + a < t`. January refers to the
target month. The sequence alone cannot establish intraday availability,
exact delivery times or the timing of corrections.

Before scoring, the design requires complete coverage, unique records,
positive finite levels and a consistent publication sequence. A gap or
contradiction makes that history unavailable until resolved. There is no
interpolation, substitution of periods or assumption that a missing report
arrived on schedule.

## Forecasting rules and selection

The tie order is persistence, two-month mean, AR(1), two-lag Ridge,
12-month mean, 12-month median and two-lag Huber regression. An exact tie
goes to the earlier rule in this list.

* **Inputs.** Regression fits use an expanding sample from the third month
  of each history through the month before the forecast. The most recent
  lag uses the first estimate and the second lag uses the second estimate
  at each row's original forecast date. AR(1) uses only the first lag.
  Refreshed validation updates these inputs through the January cutoff.
  The 12-month rules use each preceding month's latest eligible estimate,
  capped at the third, at the applicable cutoff.
* **Regression.** Each fit includes an unpenalized intercept. Ridge and Huber
  standardize both predictors using training means and population standard
  deviations recalculated for that fit. They minimize mean loss plus 0.1
  times the sum of squared slopes. Ridge uses squared residuals. Huber uses
  `r²` for `|r| ≤ d` and `2d|r| − d²` otherwise. The threshold is
  `d = 1.345 × s`, where *s* is 1.4826 times the median absolute deviation
  from the median training label. If that deviation is zero, *s* is the
  training population standard deviation. Degenerate scales or lack of
  convergence invalidate a fit.
* **Selection.** The rule with the lowest validation MAE stays in place for
  the next 12 forecasts. Fitted coefficients update monthly. None of those
  12 target values enters that January's ranking. The record includes each
  choice, its validation margin (runner-up MAE minus winning MAE) and its
  subsequent forecast errors.
* **Evaluation.** The study reports MAE, median and largest monthly absolute
  error for each procedure, the paired MAE gap and the number of years in
  which selections differ. Agreement alone does not measure accuracy.

## Planned secondary comparisons

The following checks were specified before scoring industrial production.

1. **Candidate set.** The first four rules form the smaller pool. Five
   separate comparisons add Huber or a 12-month mean or median based on
   either first estimates or the latest eligible estimates. Summaries of
   first estimates are identical under both validation procedures. The
   study also scores each rule on its own. Payroll checks include the
   four-rule pool with a 23-month window and, separately, bounded forecasts.
2. **Single-score omissions.** Each January ranking is recomputed 24 times,
   omitting one month's score at a time while keeping every fit fixed. The
   count records how often the winner changes. A second seven-rule procedure
   averages the forecasts of the 24 resulting winners, counting repeated
   winners each time. Its MAE is compared with that procedure's single-winner
   MAE. Disagreement counts refer to the single winners. The omissions do
   not constitute independent samples.
3. **Forecast bounds.** A separate comparison limits each prediction to the
   range of first estimates in that fit's training sample, in both validation
   and deployment. The study compares absolute errors and gaps against the
   unbounded pool. Bounding can suppress genuine extremes. The design keeps
   bounding separate from averaging.
4. **Payroll timing.** One comparison updates historical training rows at
   each forecast origin. A second substitutes an unavailable third estimate
   for the remaining predictor, keeping the training labels, forecast inputs
   and original scaler fixed. Both comparisons are repeated with forecast
   bounds. A separate exclusion removes 2020 from scoring alone, preserving
   its observations in subsequent training samples.

Each series and period yields twelve annual decisions. Adjacent validation
windows overlap and successive training samples share observations. Results
include failures and null differences. Associations between validation
margins and subsequent extreme errors are descriptive. Later changes to
the design are exploratory when evaluated on these same outcomes.
