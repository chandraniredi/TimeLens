# Payroll development study

**Design recorded 18 December 2026 · January 2004–December 2012**

Could a forecaster reconstruct which payroll estimates were available on each prediction date and test whether revisions changed the model selected for the next year? This exploratory study established the data and forecasting procedures for the [2013–2024 evaluation](PROTOCOL.md).

The design was recorded before calculating the four rules’ scores for this study. The 2012 payroll figures and preliminary comparisons were already known, so these results are development evidence.

## Data boundary

The outcome is the first published monthly change in seasonally adjusted US total nonfarm payroll employment, in thousands of jobs. Each forecast estimates the change for the current month before publication of its first estimate. This is a *nowcast*.

The [source audit](data/SOURCES.md) reconciles the first three estimates for each of 108 months with the archived Bureau of Labor Statistics (BLS) reports. The period starts in the first full calendar year covered by the BLS release tables. Two reports from early 2013 supply the remaining revisions for 2012. The last target month is December 2012.

For each target month, the cutoff is 09:00 New York time on the day BLS published the prior month’s first estimate. The study assumes access 30 minutes after the scheduled 08:30 embargo. Actual delivery times were not measured.

Each report supplies two predictors from the same publication.

| Predictor | Estimate used at the forecast date |
|---|---|
| Change one month earlier | First estimate |
| Change two months earlier | Second estimate |

The model can use a training outcome only after its first estimate becomes available. The audit rejects inconsistent dates, missing values and conflicting release identities. A later publication cannot supply a missing value at an earlier cutoff.

## Small model-selection check

Training starts in March 2004, the first month with both predictors. The training set expands and fitted models are re-estimated monthly. Validation starts in January 2008. Each January from 2010 through 2012, two selection procedures rank the same four candidates by mean absolute error (MAE) over the previous 24 months.

Candidates appear in the order used to break exact ties.

| Rule | Forecast |
|---|---|
| Persistence | The previous month’s change |
| Two-month mean | The average of both predictors |
| AR(1) | Ordinary least squares with an intercept and one lag |
| Ridge | A linear fit with an intercept and two standardized lags |

Ridge standardizes each predictor using the training mean and population standard deviation. The objective is mean squared error plus 0.1 times the sum of squared slopes. The intercept is unpenalized. AR(1) and Ridge use different predictors, so their difference cannot isolate the effect of regularization.

### What changes during validation?

- **Original inputs.** Each historical training and validation row uses the estimates available at that row’s forecast cutoff.
- **Refreshed inputs.** Each January, both training and validation predictors are reconstructed using the latest of the first three estimates available for each lag by the selection date. Those values may have been unavailable at the earlier forecast date.

Both procedures use the same training rows, first-estimate labels and rules. Each fit recomputes its scaling from the corresponding training predictors. Neither procedure uses revisions published after the selection date or subsequent annual benchmark updates.

### What stays fixed during scoring?

Each procedure keeps its selected rule for twelve months. Both draw from the same monthly [forecast series](results/forecasts.csv), using inputs available at each forecast date. The difference in forward MAE is the refreshed choice’s MAE minus the original choice’s MAE. A negative gap favors refreshing. If both procedures choose the same rule, their forward forecasts coincide even when their validation forecasts differ.

The records include [validation errors and prediction shifts](results/selection.csv), [annual errors](results/annual.csv) and the [2012 ranking after omitting each month from scoring](results/sensitivity_2012.csv). Each omission leaves the fitted models and forecasts unchanged.

## Scope and limitations

The tests check whether deleting, altering or masking later records changes earlier forecasts and selections. A separate check confirms that an eligible input change can move a forecast. The three annual decisions share training data and consecutive validation windows overlap by twelve months. They describe sensitivity within this sample.
