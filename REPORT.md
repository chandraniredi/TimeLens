# How payroll revisions changed model selection

**TimeLens · US nonfarm payrolls · Historical simulation · December 2026**

> The [industrial production study](research/README.md) tests the same selection procedures on a different series and expands the candidate set to include robust regression.

## Abstract

Would the same forecasting rule have won validation if the analyst had used the data available at each original forecast date? Across 144 monthly US payroll forecasts from 2013 through 2024, revising the inputs used in validation changed six of twelve annual choices among four rules. Three switches reduced subsequent mean absolute error (MAE) and three increased it. One extreme Ridge forecast in May 2020 determined the sign of the overall difference. Adding a twelve-month median reduced the number of disagreements to one or three, depending on which estimates went into the median.

A separate experiment held the training rows, first-estimate outcomes and scaling fixed. Replacing both training and prediction inputs with third estimates reduced Ridge’s absolute error in 93 months but increased its MAE by 38,431 jobs. The size of a few losses outweighed the more frequent gains.

These comparisons separate the effects of changing inputs, scoring targets and model choices. The results show why both the frequency and the size of forecast errors matter.

## 1. What changes, and when?

The target is the monthly change in seasonally adjusted US total nonfarm payroll employment. Unless otherwise indicated, all changes and errors are in **thousands of jobs**. The archive tracks three successive estimates of each month. The first estimate includes a documented correction to the April 2020 value. The third estimate can still be revised later.

[Stark and Croushore (2001)](https://www.philadelphiafed.org/the-economy/macroeconomics/forecasting-with-a-real-time-data-set-for-macroeconomists) showed that data vintage can affect lag selection and measured forecasting accuracy. This payroll study examines three related questions using the same observations.

| Question | What changes | What stays fixed |
|---|---|---|
| Did revisions affect a prediction? | Training features, current input or both | Rows, scaling, first-release labels and scoring |
| Did a model look better under a different target? | Target release used for scoring | Every forecast |
| Did validation select a different model? | Inputs available to reconstructed validation | Candidate rules, validation labels and subsequent historical forecast stream |

The [evaluation protocol](PROTOCOL.md) was [recorded](REPRODUCING.md#development-history) before the evaluation errors were computed. A [timing amendment](PROTOCOL.md#timing-amendment-after-source-audit-before-computing-extension-errors) documented a release correction before scoring. Some early 2013 and August 2024 payroll figures were already known. The evaluation is a historical reconstruction.

## 2. Data and information boundary

The [BLS revisions table](https://www.bls.gov/web/empsit/cesnaicsrev.htm) and [archived reports](https://www.bls.gov/bls/news-release/empsit.htm) agree on all 756 estimates for January 2004 through December 2024. The 254 reports cover 252 observation months, with two additional publications needed to complete the final revisions. Both sources come from BLS, so the agreement checks data handling without independently validating the survey estimates.

* **Development.** The [development sample](DESIGN.md) covers January 2004 through December 2012. The first training target was March 2004.
* **Evaluation.** All 144 target months from January 2013 through December 2024 have forecasts, first- and third-estimate scores and matched comparisons. The fitted regressions use an expanding sample of 106 to 249 training rows.
* **Timing.** The forecast for each month is made at 09:00 Eastern on the day the previous month’s report becomes available, normally 30 minutes after the printed embargo. Each historical training row retains the lag estimates available at its forecast date. Its first-estimate label enters training only after publication.
* **Exceptions.** The October 2013 forecast uses the delayed 22 October release. The 8 May 2020 report was corrected on 11 May. The replay assigns the corrected values a conservative availability bound of 08:30 Eastern on 12 May and sets the forecast cutoff to 09:00 that day. April’s corrected first estimate was 37,000 jobs lower than initially announced. For September 2023 the printed change from the second to the third estimate is −34, while 262 − 297 equals −35. The [source audit](data/SOURCES.md) preserves the printed cell and verifies the estimates against the reports.

**January 2013 illustrates the role of the scoring target.** The 4 January report supplied December’s first estimate of +155 and November’s second estimate of +161. Ridge predicted +134.862. January’s first estimate was +157 and its third was +148. The error therefore fell from 22.138 to 13.138 without any change in the forecast.

## 3. Estimators and evaluation

The operational forecast series A uses $x_t=(y_{t-1}^{(1)},y_{t-2}^{(2)})$, where each superscript denotes the estimate number. Persistence predicts the first coordinate. The two-month mean averages the coordinates. AR(1) fits a linear regression with an intercept on the first coordinate. Two-lag ordinary least squares (OLS) and Ridge use both. Each regression is refitted monthly.

With population-standardized training columns $z_i$, Ridge minimizes

$$
\frac{1}{n}\sum_i (y_i^{(1)}-b-z_i^\top w)^2 + 0.1\lVert w\rVert_2^2 .
$$

The intercept is unpenalized. On a sum-of-squares scale the penalty is $0.1n$. OLS sets the penalty to zero. The development study fixed the Ridge penalty before the evaluation errors were computed. The evaluation uses absolute error even though the fitting objective uses squared error.

### Controlled revisions

At each forecast date the comparison holds training rows, labels and the historical scaler fixed. Replacing training predictors requires refitting both intercept and slopes. The later third estimates may have been unavailable at the forecast date, so the revised cases measure the effect of hindsight.

| Training features | Original input | Third-estimate input |
|---|---:|---:|
| Original | B | D |
| Third estimates | E | C |

The operational forecasts are saved before joining outcomes. The matched experiment recomputes the historical forecast in case B, which agrees numerically with A at every forecast date. For either the prediction or its absolute error, the total change decomposes as

$$
C-B=(E-B)+(D-B)+(C-D-E+B).
$$

The terms measure the contributions of training predictors, current predictors and their interaction. For a fixed linear fit, the current-input effect is the sum of the two lag revisions weighted by their slopes in original units. Absolute error can show an interaction even when a prediction changes additively.

### Annual selection

Each January, the procedure selects the candidate with the lowest MAE over the preceding 24 months. Exact ties favor persistence, the two-month mean, AR(1) and Ridge in that order. Two-lag OLS is a separate comparator. Each validation fit uses only labels available by its historical cutoff and computes its own scaling. The original procedure uses predictors available at each row’s forecast date. The refreshed procedure replaces both training and validation predictors with the latest of the first three estimates available by the January decision.

The refreshed ranking is feasible in January, although it can use revisions that were unavailable when the validation forecasts were first made. For the next twelve months, both selected rules draw on the same operational forecast series. The **selection gap** is the refreshed choice’s forward MAE minus the original choice’s forward MAE. A negative value favors refreshing.

## 4. Results

### Simpler benchmarks were competitive

| Method | First MAE | Third MAE | First MAE excluding 2020 | Third MAE excluding 2020 |
| --- | ---: | ---: | ---: | ---: |
| Persistence | **452.92** | **468.29** | 106.11 | 114.94 |
| Two-month mean | 471.84 | 485.16 | **100.23** | **106.83** |
| AR(1) | 806.94 | 826.95 | 134.86 | 145.64 |
| Two-lag Ridge | 1,137.28 | 1,157.67 | 144.18 | 155.39 |
| Two-lag OLS | 1,420.19 | 1,440.16 | 145.83 | 156.57 |

For persistence and the two-month mean, changing the scoring release alone reversed the monthly winner in **21 of 144 months**. Three months had a tie on at least one release and 120 retained the same strict winner. Persistence had the lowest full-period MAE under either target. When 2020 was excluded from scoring, the two-month mean had the lowest MAE under both targets. [Monthly errors](extension/errors.csv) · [Mean errors](extension/metrics.csv)

### Hindsight helped often and hurt on average for Ridge

| Matched test, 144 months | Ridge | OLS |
|---|---:|---:|
| B · historical MAE | 1,137.28 | 1,420.19 |
| D · change input only | 1,132.55 | 1,413.20 |
| E · change training only | 1,181.86 | 1,355.70 |
| C · change both | 1,175.71 | 1,347.40 |
| **C minus B** | **+38.43** | **−72.80** |
| Months improved / worsened | 93 / 51 | 95 / 49 |
| Mean absolute prediction shift from changing input only | 20.70 | 25.84 |

For Ridge, the contributions to the mean change in absolute error were +44.582 from training predictors, −4.730 from the current input and −1.422 from their interaction. The total from unrounded values was +38.431. The corresponding contributions to the mean signed change in predictions were −48.016, +4.154 and +0.616, totaling −43.245. The average prediction moved downward while the average absolute error increased. Changing only the current input moved Ridge predictions about 20% less than OLS predictions on average. Both models had higher historical MAE than persistence. [Paired predictions and slopes](extension/paired.csv) · [Contrasts](extension/contrasts.csv)

### The two selectors disagreed in half the years with four candidates

| Year of disagreement | Original | Refreshed | Forward MAE gap |
|---|---|---|---:|
| 2013 | AR(1) | Ridge | −4.63 |
| 2014 | Mean | Ridge | +0.73 |
| 2016 | Ridge | Mean | +6.09 |
| 2018 | AR(1) | Ridge | −17.51 |
| 2020 | Mean | Ridge | +7,501.76 |
| 2024 | Persistence | Mean | −12.83 |

In the six remaining years both procedures chose the same rule and produced identical forecasts. Across all 144 months the original and refreshed choices had MAEs of 472.49 and 1,095.29. The gap was **+622.80 thousand jobs**. Its sign depended on 2020. [All annual choices](extension/annual.csv) · [Validation predictions](extension/validation.csv)

### Sensitivity to the scoring window

| Scoring set | Months | Selection gap | Ridge C minus B |
|---|---:|---:|---:|
| All planned months | 144 | +622.80 | +38.43 |
| Without 2020, specified in advance | 132 | −2.56 | −1.55 |
| Without May 2020 only, post hoc | 143 | −45.49 | −16.11 |

Across the twelve single-year omissions the selection gap ranged from −2.56 to +681.01 and the Ridge contrast from −1.55 to +42.73. Only excluding 2020 reversed both signs. All fitted models and annual selections stayed fixed, so 2020 observations still affected later fits. These ranges quantify the effect of the scoring window. They provide no estimate of sampling uncertainty. [Omissions](extension/omissions.csv)

## 5. Why did May 2020 matter?

**Exploratory diagnosis.** At the January 2020 decision, the two-month mean narrowly beat Ridge under the original validation inputs (72.52 versus 73.78). Refreshing the inputs reversed the ranking (77.67 versus 76.41). Both decisions preceded the spring shock.

The May predictors were April’s corrected first estimate of −20,537 and March’s second estimate of −881. The two-month mean predicted −10,709. Ridge extrapolated a loss of **106.90 million jobs**, while the first report showed a gain of 2.509 million. The fixed model has no output bounds. A second least-squares implementation reproduced the implausible forecast, which remains in the evaluation.

April’s collapse entered the May forecast twice, as the newest training label and as the first lag. Removing only the newest training loss term while holding the full scaler and penalty fixed gives a prediction of −9,677.89 thousand jobs. Adding that term changes the prediction by −97,219.55. The exact update for this Ridge fit is

$$
\widehat{y}_{\mathrm{full}}(q)-\widehat{y}_{\mathrm{reduced}}(q)
=\frac{q^\top H^{-1}v}{1+v^\top H^{-1}v}
\left(y_{\mathrm{last}}-v^\top\theta_{\mathrm{reduced}}\right).
$$

Here $q$ is the current standardized predictor vector with intercept, $v$ is the last training row with intercept and $H$ is the reduced design cross-product plus the original penalty matrix. The residual was −20,323.64 and the multiplier was 4.784. The extreme input amplified the large residual. This calculation measures the contribution of one observation to the fit and makes no causal claim about the pandemic. [Code](src/influence.py) · [Monthly diagnostics](extension/influence.csv) · [January validation scores](extension/decisions.csv)

## 6. Does the candidate set matter?

**Exploratory analysis.** After the four-rule evaluation, two additional comparisons each introduced one trailing median. The January decision dates, 24-month validation windows, first-estimate outcomes and 144 forward months stayed fixed. Two-lag OLS remained outside the selection pool. The median ranked last in the event of a tie. Each row below represents one candidate set. A disagreement means the two procedures selected different rules for the same year.

| Candidate set | Years of disagreement | Median selected out of 24 choices | Forward MAE gap, thousands |
|---|---|---:|---:|
| Original four | 2013, 2014, 2016, 2018, 2020, 2024 | — | +622.7997 |
| Add median of first estimates | 2024 | 23 | +1.8125 |
| Add median of latest available estimates | 2014, 2023, 2024 | 20 | −4.7292 |

Both medians use exactly the previous twelve observation months. The first uses their first estimates under both validation policies, so revisions cannot affect its validation forecasts. The second uses the latest available estimate among releases 1–3 at each original forecast date or at the January refresh, respectively. All forward predictions respect their own monthly cutoffs. The gap is refreshed minus original forward MAE, averaged across all months.

Both selectors picked the median for 2020 in both expanded pools. The extreme May Ridge error remains part of the four-rule comparison and no longer drives the expanded comparison. With first estimates the sole disagreement came in 2024. The original selector picked the median (forward MAE 69.75), while the refreshed selector picked the two-month mean (91.50).

In 2014 the historical two-month mean beat the latest-available median by only 0.0208 thousand jobs in validation (41.5208 versus 41.5417). One of the three disagreements therefore reflects a near tie. The median also uses a longer history than the original rules, so the comparison cannot isolate the effect of robustness or establish an optimal window length. The controlled Ridge comparison is unchanged. The [median analysis](src/median_check.py) runs with `python src/median_check.py` in the study environment.

## 7. Limits and reproduction

This study covers a single series, a small candidate set, twelve dependent decisions and the first three estimates for each month. Successive training samples and validation windows overlap. The results depend on the model set, loss function and treatment of extreme observations. They do not establish a generally superior selection policy. The [industrial production study](research/PLAN.md) tests Huber regression and sensitivity to the candidate set in a different archive.

The [reproduction guide](REPRODUCING.md) explains how the program filters records before each forecast. A separate batch audit reads the complete extract and can halt the calculation if later records are corrupt. The numerical cross-checks share the same source data. The [offline explorer](docs/TimeLens.html) contains every outcome, including those initially hidden for illustration.

The development study ran on Windows. The evaluation also ran on Linux. This project has not undergone formal peer review. [Project credits](README.md#development-notes)
