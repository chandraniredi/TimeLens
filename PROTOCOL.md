# Payroll evaluation protocol

**Design recorded 18 December 2026 · January 2013–December 2024**

The [development study](DESIGN.md) established the candidate rules and forecast calendar. This protocol was recorded before computing errors for the evaluation period. Some early 2013 and August 2024 payroll figures were already known, as was the pandemic shock. The study reconstructs historical forecasts retrospectively.

## Scope

The evaluation asks how revising historical inputs affects individual predictions, which rule wins validation and how accurately the selected rule forecasts the next twelve months.

The target is the first estimate of the monthly change in seasonally adjusted US total nonfarm payroll employment, in thousands of jobs. The archive covers the first three estimates. The third is an alternative scoring target and remains subject to later revisions.

The evaluation includes all **144 months** from January 2013 through December 2024, including extreme errors in 2020. It ends before the joint publication of two initial monthly estimates in 2025. January 2013 was selected in advance as the worked example.

### Forecast calendar and models

The [source audit](data/SOURCES.md) reconciles the BLS revisions table with archived reports using actual publication dates. Each forecast cutoff falls in the target month, before its first estimate. The previous month’s first estimate and the preceding month’s second estimate must come from a single report. The assumed cutoff is 09:00 Eastern, 30 minutes after the 08:30 embargo, subject to the timing amendment below. Unresolved inconsistencies, missing values, duplicate release identities or unsupported dates halt the calculation. No target is dropped or imputed.

Training begins in March 2004 and expands monthly. Each training label is the first estimate, available by the historical fit date. The four candidates, in tie order, are persistence, the two-month mean, AR(1) and two-lag Ridge. The [model definitions](DESIGN.md#small-model-selection-check) fix the Ridge penalty at 0.1 times the squared slope norm on a mean squared loss scale. The intercept is unpenalized. A two-lag ordinary least squares fit (OLS) provides a comparison with the same predictors as Ridge. It is excluded from model selection. The protocol specifies no tuning or randomization.

## Measurements in order

### 1. Historical forecasts and annual selection

The operational replay, **A**, produces a [forecast ledger](extension/forecasts.csv) from records available at each historical cutoff before joining outcomes. Each January, the procedure chooses the rule with the lowest mean absolute error (MAE) over the preceding 24 months. It keeps the rule for twelve months and refits its coefficients monthly.

The two rankings differ in the training and validation predictors used to reconstruct those 24 forecasts. The original ranking uses the estimates available at each historical forecast date. The refreshed ranking uses the latest of the first three estimates available by the January decision. Each reconstructed fit recomputes its own scaling.

Both selected rules are scored on the same operational forecast stream. The measures are the number of disagreements in twelve decisions and the refreshed choice’s forward MAE minus the original choice’s MAE, annually and across all months. This comparison measures the difference between two feasible procedures. It does not measure regret relative to the best rule chosen in hindsight.

### 2. Controlled changes to predictors

At each forecast date, four Ridge comparisons use identical training rows, first-estimate labels and a common scaler derived from the historical training predictors. Two sets of fitted coefficients each generate two predictions.

| Case | Training predictors | Current predictors |
|---|---|---|
| B | Original | Original |
| D | Original | Third estimates |
| E | Third estimates | Original |
| C | Third estimates | Third estimates |

Changing the training data refits both slopes and intercept. Third estimates may be unavailable at the forecast cutoff, so these are hindsight diagnostics. Case B must reproduce A numerically.

The primary contrast is **MAE(C) − MAE(B)** against first estimates. A negative value means the use of later information reduced the apparent error. For predictions and absolute errors separately, the training effect is E − B, the current-input effect is D − B, and the interaction is C − D − E + B. The same analysis applies to two-lag OLS. The mean absolute difference between predictions D and B measures sensitivity to a change in the current predictors alone.

### 3. Alternative scoring target

The same operational predictions are scored against the first and third estimates. The comparison reports each model’s MAE for both targets and the number of months in which persistence and the two-month mean exchange places as the more accurate rule. Ties are counted separately.

### 4. Sensitivity to individual years

The analysis reports annual outcomes and the range of each signed contrast after omitting each year from scoring in turn. The exclusion of 2020 was specified in advance. All forecasts and model choices remain fixed, so later fits retain information from 2020. The analysis is descriptive. Training histories and validation windows overlap, and the protocol sets no threshold for a practically meaningful improvement.

## Verification

The checks cover forecast dates, changes to future records, responses to eligible inputs, score identities and an independent numerical implementation. The [reproduction guide](REPRODUCING.md) documents the archived inputs, saved forecasts, comparison tables and offline explorer.

## Timing amendment after source audit, before computing extension errors

The [8 May 2020 report, page 1](https://www.bls.gov/news.release/archives/empsit_05082020.pdf) was corrected on 11 May for total nonfarm payrolls. The archived report and revisions table both contain the correction. The study assigns the three corrected figures a conservative availability bound of 08:30 Eastern on 12 May and sets that month’s forecast cutoff to 09:00 the same day. The exact distribution time of the correction is unknown.

The April 2020 scoring label is the corrected first estimate of −20,537 thousand jobs, 37 thousand below the initial announcement. The replay therefore differs from a reconstruction of the first newswire report. The October 2013 forecast also follows the actual delayed publication date of 22 October. These timing adjustments leave the sample, models and metrics unchanged.

The audit found a discrepancy in one derived September 2023 change. All three underlying estimates agree across the archives. The extract preserves the printed difference, while calculations use the estimates themselves. The [source notes](data/SOURCES.md#one-discrepancy-in-a-derived-field) document the arithmetic and the December report that confirms it.
