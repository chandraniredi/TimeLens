# The 43-year replay in numbers

Exploratory US industrial production results. Error gaps are refreshed minus original mean absolute error (MAE) in percentage points of monthly growth. Negative values favor refreshing. [Methods and interpretation](README.md).

## Training history and candidate pool

Each row shows annual disagreements and the error gap. Restarted histories begin nine years before the first scored January. Continuous fits start in 1973. The 1992–2003 restart with seven rules is the original primary comparison.

| Years | Fit | Start | Rules | Differ | Original | Refreshed | Gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1982–1991 | continuous | 1973 | 7 | 4 | 0.45093 | 0.42835 | -0.02257 |
| 1982–1991 | restart | 1973 | 7 | 4 | 0.45093 | 0.42835 | -0.02257 |
| 1982–1991 | continuous | 1973 | 4 | 4 | 0.42271 | 0.42707 | +0.00436 |
| 1982–1991 | restart | 1973 | 4 | 4 | 0.42271 | 0.42707 | +0.00436 |
| 1992–2003 | continuous | 1973 | 7 | 5 | 0.36098 | 0.35404 | -0.00694 |
| 1992–2003 | restart | 1983 | 7 | 3 | 0.37045 | 0.36296 | -0.00749 |
| 1992–2003 | continuous | 1973 | 4 | 6 | 0.36441 | 0.37794 | +0.01353 |
| 1992–2003 | restart | 1983 | 4 | 5 | 0.36966 | 0.37563 | +0.00598 |
| 2004–2012 | continuous | 1973 | 7 | 1 | 0.53533 | 0.53496 | -0.00037 |
| 2004–2012 | restart | 1995 | 7 | 4 | 0.56275 | 0.54236 | -0.02039 |
| 2004–2012 | continuous | 1973 | 4 | 1 | 0.51491 | 0.52715 | +0.01223 |
| 2004–2012 | restart | 1995 | 4 | 4 | 0.53672 | 0.52137 | -0.01535 |
| 2013–2024 | continuous | 1973 | 7 | 1 | 0.67605 | 0.67530 | -0.00074 |
| 2013–2024 | restart | 2004 | 7 | 1 | 0.66020 | 0.65946 | -0.00074 |
| 2013–2024 | continuous | 1973 | 4 | 1 | 0.70108 | 0.69965 | -0.00143 |
| 2013–2024 | restart | 2004 | 4 | 0 | 0.69224 | 0.69224 | +0.00000 |
| 1982–2024 | continuous | 1973 | 7 | 11 | 0.50631 | 0.49884 | -0.00747 |
| 1982–2024 | continuous | 1973 | 4 | 12 | 0.50342 | 0.51037 | +0.00695 |

## Annual differences with seven candidates

From 1982 through 2003 the signed gaps account for **96.2%** of the net improvement. All years have 12 targets. A year with identical choices contributes zero. The original study and this longer replay share targets.

| Year | Original | Refreshed | Original MAE | Refreshed MAE | Gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1983 | Two-month mean | AR(1) | 0.55207 | 0.57468 | +0.02261 |
| 1987 | AR(1) | Median (latest) | 0.28869 | 0.28936 | +0.00067 |
| 1988 | AR(1) | Median (latest) | 0.19235 | 0.18262 | -0.00972 |
| 1991 | Mean (latest) | AR(1) | 0.45137 | 0.21207 | -0.23930 |
| 1994 | Huber | AR(1) | 0.24090 | 0.25839 | +0.01749 |
| 1999 | Median (latest) | Mean (latest) | 0.22146 | 0.19794 | -0.02352 |
| 2000 | Mean (latest) | Huber | 0.38564 | 0.28922 | -0.09642 |
| 2002 | AR(1) | Two-lag Ridge | 0.34532 | 0.33285 | -0.01247 |
| 2003 | Two-lag Ridge | AR(1) | 0.35056 | 0.38218 | +0.03162 |
| 2010 | Two-lag Ridge | Huber | 0.46853 | 0.46521 | -0.00331 |
| 2014 | Mean (latest) | Median (latest) | 0.50148 | 0.49256 | -0.00892 |

Removing one year from scoring reversed the gap in 0 of 43 cases. Removing two years reversed it in 1 of 903 cases. All fits and choices remain fixed. [All omissions](omissions.csv).

| First omitted | Second omitted | Remaining gap |
| --- | ---: | ---: |
| 1991 | 2000 | +0.00035 |

## One rule or annual selection?

The selectors compare seven rules. Fixed methods keep one rule throughout, refitting coefficients monthly. The combinations use all seven forecasts each month. Tail loss here means the largest observed absolute error.

| Continuous 1982–2024 | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 0.62719 | 0.45410 | 12.63680 |
| Two-month mean | 0.57336 | 0.41119 | 10.98305 |
| AR(1) | 0.51256 | 0.36550 | 9.09411 |
| Two-lag Ridge | 0.50021 | 0.37083 | 9.88050 |
| Mean (latest) | 0.50999 | 0.37514 | 10.78818 |
| Median (latest) | 0.51130 | 0.37260 | 10.94235 |
| Huber | 0.49634 | 0.37223 | 10.18464 |
| Mean of seven | 0.50362 | 0.37725 | 9.35893 |
| Median of seven | 0.50154 | 0.37154 | 9.88050 |
| Original selector | 0.50631 | 0.37568 | 10.78818 |
| Refreshed selector | 0.49884 | 0.36615 | 10.78818 |

The [combined CSV](benchmarks.csv) also contains the six shorter histories. Payroll errors are in thousands of jobs. Errors are reported separately for each series.

## Rounding sensitivity

Across 512 synthetic histories, the 1991 decision pair changed in 96 cases and the 2000 pair changed in 0. These are sensitivity checks under a particular rounding model. The ranges are descriptive.

| Forward targets | Minimum gap | Maximum gap | Negative gaps |
| --- | ---: | ---: | ---: |
| Archived | -0.00979720 | -0.00002430 | 512 |
| Synthetic | -0.00962953 | -0.00009908 | 512 |
