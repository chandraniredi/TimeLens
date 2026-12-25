# Evidence tables

Generated from [policy results](summary.csv), [decisions](decisions.csv), [standalone scores](standalone.csv) and [timing diagnostics](timing.csv). Read the [interpretation](README.md) and [design](PLAN.md) alongside these figures.

MAE is mean absolute error. The gap is refreshed minus original MAE. Negative values favor refreshing. Each full run covers 144 target months and 12 January decisions. Margins are validation MAE of the runner-up minus the selected model. Deletions count changes when one of the 24 monthly validation scores is dropped, keeping every fit fixed. In the averaging experiment disagreement counts refer to the underlying single winners.

## Primary comparison and transfer checks

Percentage points of monthly growth. Only the first row is primary. The other production series and periods are secondary.

| Series | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Total 1992–2003 | 3/12 | 0.37045 | 0.36296 | -0.00749 | 0.31635 | 0.31488 | 1.53275 | 1.53275 |
| Total 2013–2024 | 1/12 | 0.66020 | 0.65946 | -0.00074 | 0.39129 | 0.39080 | 11.58580 | 11.58580 |
| Manufacturing 2013–2024 | 3/12 | 0.73547 | 0.73065 | -0.00482 | 0.40101 | 0.37940 | 13.99049 | 13.99049 |
| Mining 2013–2024 | 5/12 | 1.23867 | 1.23248 | -0.00620 | 1.03934 | 1.01966 | 6.73485 | 6.73485 |
| Utilities 2013–2024 | 4/12 | 2.68075 | 2.69081 | +0.01007 | 2.31368 | 2.26143 | 9.62569 | 9.29624 |

## Years of disagreement

### Primary seven-rule decisions in percentage points

| Year | Original | Margin | Deletions | MAE | Refreshed | Margin | Deletions | MAE | Gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1993 | Two-lag Ridge | 0.00383 | 3 | 0.23333 | AR(1) | 0.00634 | 1 | 0.22404 | -0.00929 |
| 1999 | Median (latest) | 0.00117 | 7 | 0.22146 | AR(1) | 0.00500 | 6 | 0.25175 | +0.03029 |
| 2000 | Mean (latest) | 0.01151 | 2 | 0.38564 | AR(1) | 0.00198 | 7 | 0.27475 | -0.11089 |

### Original four-rule payroll decisions in thousands of jobs

| Year | Original | Margin | Deletions | MAE | Refreshed | Margin | Deletions | MAE | Gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2013 | AR(1) | 0.103 | 13 | 51.845 | Two-lag Ridge | 2.242 | 1 | 47.212 | -4.634 |
| 2014 | Two-month mean | 3.062 | 0 | 55.958 | Two-lag Ridge | 1.610 | 7 | 56.685 | +0.727 |
| 2016 | Two-lag Ridge | 0.513 | 11 | 67.164 | Two-month mean | 2.028 | 4 | 73.250 | +6.086 |
| 2018 | AR(1) | 0.680 | 5 | 83.892 | Two-lag Ridge | 0.166 | 10 | 66.385 | -17.507 |
| 2020 | Two-month mean | 1.259 | 3 | 4,559.583 | Two-lag Ridge | 1.258 | 5 | 12,061.342 | +7,501.758 |
| 2024 | Persistence | 5.229 | 1 | 104.333 | Two-month mean | 16.792 | 0 | 91.500 | -12.833 |

### Expanded seven-rule payroll decisions in thousands of jobs

| Year | Original | Margin | Deletions | MAE | Refreshed | Margin | Deletions | MAE | Gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 | Mean (latest) | 0.913 | 5 | 48.368 | Median (latest) | 1.049 | 0 | 45.000 | -3.368 |
| 2023 | Persistence | 9.458 | 4 | 102.583 | Median (latest) | 4.312 | 9 | 69.625 | -32.958 |
| 2024 | Persistence | 5.229 | 5 | 104.333 | Two-month mean | 16.792 | 0 | 91.500 | -12.833 |

## Sensitivity to individual years

This exploratory check excludes one year at a time from the primary score. Every row retains 132 observations with the same fitted models and annual choices. These gaps describe dependence on this historical sample.

| Omitted year | Gap in percentage points |
| --- | ---: |
| 1992 | -0.008171 |
| 1993 | -0.007327 |
| 1994 | -0.008171 |
| 1995 | -0.008171 |
| 1996 | -0.008171 |
| 1997 | -0.008171 |
| 1998 | -0.008171 |
| 1999 | -0.010925 |
| 2000 | +0.001909 |
| 2001 | -0.008171 |
| 2002 | -0.008171 |
| 2003 | -0.008171 |

## Training revisions in isolation

Payroll error changes in thousands of jobs. Frozen rows keep original inputs. Available rows use updates visible at each fit. Future rows replace one additional field with the third estimate. The query and scaler stay fixed.

| Bound | Months | Available − frozen | Future − available |
| --- | ---: | ---: | ---: |
| None | 144 | -32.323711 | +76.905941 |
| None | 132 | -0.825369 | +0.007406 |
| Training range | 144 | -13.330903 | +0.229385 |
| Training range | 132 | -0.825369 | +0.007406 |

## All specifications

The four candidates include persistence, the two-month mean, AR(1) and Ridge. The seven-rule set adds a 12-month mean and median using the latest eligible estimates, and Huber regression. First and latest refer to the 12-month summaries. Standalone forecasts use each model for every month.

### Total 1992–2003 · pp

| Policy | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven | 3/12 | 0.37045 | 0.36296 | -0.00749 | 0.31635 | 0.31488 | 1.53275 | 1.53275 |
| Four | 5/12 | 0.36966 | 0.37563 | +0.00598 | 0.30373 | 0.29951 | 1.89268 | 2.50549 |
| Four + mean (latest) | 4/12 | 0.36885 | 0.36394 | -0.00492 | 0.31635 | 0.31488 | 1.53275 | 1.53275 |
| Four + median (latest) | 6/12 | 0.36222 | 0.36733 | +0.00511 | 0.31575 | 0.31488 | 1.29799 | 1.29799 |
| Four + Huber | 3/12 | 0.36805 | 0.37398 | +0.00593 | 0.30564 | 0.30149 | 1.83457 | 2.50549 |
| Four + mean (first) | 6/12 | 0.36651 | 0.36903 | +0.00252 | 0.31731 | 0.31488 | 1.43316 | 1.43316 |
| Four + median (first) | 5/12 | 0.37147 | 0.36912 | -0.00235 | 0.30373 | 0.30366 | 1.33358 | 1.33358 |
| Seven, bounded | 3/12 | 0.37045 | 0.36296 | -0.00749 | 0.31635 | 0.31488 | 1.53275 | 1.53275 |
| Seven, averaged | 3/12 | 0.36342 | 0.35946 | -0.00396 | 0.29036 | 0.29279 | 1.52297 | 1.53275 |

| Standalone model | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 0.43888 | 0.33732 | 2.25351 |
| Two-month mean | 0.39662 | 0.34525 | 2.50549 |
| AR(1) | 0.36311 | 0.28110 | 1.74863 |
| Two-lag Ridge | 0.35365 | 0.27376 | 1.89268 |
| Mean (latest) | 0.36985 | 0.33191 | 1.53275 |
| Median (latest) | 0.37744 | 0.33866 | 1.29799 |
| Huber | 0.35264 | 0.26801 | 1.83457 |
| Mean (first) | 0.37246 | 0.31611 | 1.43316 |
| Median (first) | 0.37603 | 0.33188 | 1.33358 |

### Total 2013–2024 · pp

| Policy | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven | 1/12 | 0.66020 | 0.65946 | -0.00074 | 0.39129 | 0.39080 | 11.58580 | 11.58580 |
| Four | 0/12 | 0.69224 | 0.69224 | +0.00000 | 0.39672 | 0.39672 | 11.20418 | 11.20418 |
| Four + mean (latest) | 1/12 | 0.68888 | 0.69144 | +0.00256 | 0.39129 | 0.40597 | 11.20418 | 11.20418 |
| Four + median (latest) | 1/12 | 0.67249 | 0.67454 | +0.00205 | 0.38934 | 0.38478 | 11.20418 | 11.20418 |
| Four + Huber | 2/12 | 0.67230 | 0.66630 | -0.00599 | 0.41507 | 0.39363 | 11.58580 | 11.58580 |
| Four + mean (first) | 2/12 | 0.68673 | 0.69217 | +0.00544 | 0.39250 | 0.42807 | 11.20418 | 11.20418 |
| Four + median (first) | 2/12 | 0.68043 | 0.68208 | +0.00165 | 0.38430 | 0.37199 | 11.20418 | 11.20418 |
| Seven, bounded | 1/12 | 0.66020 | 0.65946 | -0.00074 | 0.39129 | 0.39080 | 11.58580 | 11.58580 |
| Seven, averaged | 1/12 | 0.65827 | 0.65642 | -0.00185 | 0.38755 | 0.37964 | 11.58580 | 11.58580 |

| Standalone model | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 0.90866 | 0.63721 | 12.63680 |
| Two-month mean | 0.83553 | 0.50867 | 10.98305 |
| AR(1) | 0.69232 | 0.40995 | 11.01369 |
| Two-lag Ridge | 0.69603 | 0.39923 | 11.20418 |
| Mean (latest) | 0.68469 | 0.39490 | 10.78818 |
| Median (latest) | 0.63900 | 0.37609 | 10.94235 |
| Huber | 0.66739 | 0.41198 | 11.58580 |
| Mean (first) | 0.67976 | 0.39250 | 10.80292 |
| Median (first) | 0.64353 | 0.36816 | 10.99084 |

### Manufacturing 2013–2024 · pp

| Policy | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven | 3/12 | 0.73547 | 0.73065 | -0.00482 | 0.40101 | 0.37940 | 13.99049 | 13.99049 |
| Four | 0/12 | 0.78877 | 0.78877 | +0.00000 | 0.40433 | 0.40433 | 15.06727 | 15.06727 |
| Four + mean (latest) | 1/12 | 0.74751 | 0.74728 | -0.00023 | 0.39638 | 0.38747 | 13.16269 | 13.16269 |
| Four + median (latest) | 2/12 | 0.79376 | 0.78846 | -0.00530 | 0.38563 | 0.40101 | 15.06727 | 15.06727 |
| Four + Huber | 0/12 | 0.72529 | 0.72529 | +0.00000 | 0.41734 | 0.41734 | 13.99049 | 13.99049 |
| Four + mean (first) | 2/12 | 0.77485 | 0.78225 | +0.00740 | 0.38622 | 0.38622 | 15.06727 | 15.06727 |
| Four + median (first) | 1/12 | 0.77407 | 0.77533 | +0.00126 | 0.40376 | 0.39143 | 15.06727 | 15.06727 |
| Seven, bounded | 3/12 | 0.73547 | 0.73065 | -0.00482 | 0.40101 | 0.37940 | 13.99049 | 13.99049 |
| Seven, averaged | 3/12 | 0.73609 | 0.73005 | -0.00604 | 0.40202 | 0.37940 | 13.78354 | 13.92150 |

| Standalone model | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 0.99729 | 0.62372 | 17.49332 |
| Two-month mean | 0.95936 | 0.53272 | 13.39602 |
| AR(1) | 0.77317 | 0.41048 | 15.48441 |
| Two-lag Ridge | 0.79848 | 0.39920 | 15.06727 |
| Mean (latest) | 0.74178 | 0.39778 | 13.16269 |
| Median (latest) | 0.71031 | 0.37416 | 13.60879 |
| Huber | 0.72477 | 0.44424 | 13.99049 |
| Mean (first) | 0.73237 | 0.39189 | 13.20923 |
| Median (first) | 0.69599 | 0.41447 | 13.69849 |

### Mining 2013–2024 · pp

| Policy | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven | 5/12 | 1.23867 | 1.23248 | -0.00620 | 1.03934 | 1.01966 | 6.73485 | 6.73485 |
| Four | 3/12 | 1.18784 | 1.17435 | -0.01349 | 0.87680 | 0.91955 | 6.73485 | 6.73485 |
| Four + mean (latest) | 2/12 | 1.24012 | 1.22782 | -0.01230 | 0.99288 | 0.99288 | 6.73485 | 6.73485 |
| Four + median (latest) | 2/12 | 1.24481 | 1.23376 | -0.01105 | 1.05345 | 1.01966 | 6.73485 | 6.73485 |
| Four + Huber | 3/12 | 1.19700 | 1.18951 | -0.00749 | 0.93844 | 0.96947 | 6.73485 | 6.73485 |
| Four + mean (first) | 2/12 | 1.26217 | 1.24674 | -0.01544 | 1.02311 | 1.00953 | 6.73485 | 6.73485 |
| Four + median (first) | 2/12 | 1.26241 | 1.24657 | -0.01585 | 1.06798 | 1.02380 | 6.73485 | 6.73485 |
| Seven, bounded | 5/12 | 1.23867 | 1.23248 | -0.00620 | 1.03934 | 1.01966 | 6.73485 | 6.73485 |
| Seven, averaged | 5/12 | 1.22831 | 1.23138 | +0.00307 | 1.01187 | 1.02111 | 6.73485 | 6.73485 |

| Standalone model | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 1.46098 | 1.01321 | 11.04201 |
| Two-month mean | 1.34131 | 1.04078 | 7.32266 |
| AR(1) | 1.17435 | 0.91955 | 6.73485 |
| Two-lag Ridge | 1.20664 | 0.94590 | 6.80776 |
| Mean (latest) | 1.23994 | 0.96107 | 6.88772 |
| Median (latest) | 1.21684 | 0.96621 | 6.43716 |
| Huber | 1.19224 | 0.91828 | 6.73557 |
| Mean (first) | 1.25250 | 0.99239 | 7.12978 |
| Median (first) | 1.23105 | 0.96953 | 6.95722 |

### Utilities 2013–2024 · pp

| Policy | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven | 4/12 | 2.68075 | 2.69081 | +0.01007 | 2.31368 | 2.26143 | 9.62569 | 9.29624 |
| Four | 2/12 | 2.67615 | 2.66255 | -0.01360 | 2.31368 | 2.30801 | 9.62569 | 9.29624 |
| Four + mean (latest) | 2/12 | 2.67615 | 2.69342 | +0.01726 | 2.31368 | 2.26143 | 9.62569 | 9.29624 |
| Four + median (latest) | 2/12 | 2.67615 | 2.69081 | +0.01466 | 2.31368 | 2.26143 | 9.62569 | 9.29624 |
| Four + Huber | 4/12 | 2.68075 | 2.66362 | -0.01712 | 2.31368 | 2.30801 | 9.62569 | 9.29624 |
| Four + mean (first) | 2/12 | 2.67615 | 2.68857 | +0.01241 | 2.31368 | 2.26143 | 9.62569 | 9.29624 |
| Four + median (first) | 2/12 | 2.67615 | 2.68289 | +0.00674 | 2.31368 | 2.26143 | 9.62569 | 9.29624 |
| Seven, bounded | 4/12 | 2.68075 | 2.69081 | +0.01007 | 2.31368 | 2.26143 | 9.62569 | 9.29624 |
| Seven, averaged | 4/12 | 2.67492 | 2.68006 | +0.00514 | 2.33127 | 2.26203 | 9.55706 | 9.29624 |

| Standalone model | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 4.68702 | 3.67724 | 18.78327 |
| Two-month mean | 3.73690 | 3.04305 | 14.77553 |
| AR(1) | 2.71627 | 2.25715 | 9.29624 |
| Two-lag Ridge | 2.64156 | 2.26143 | 9.62569 |
| Mean (latest) | 2.91703 | 2.16483 | 12.23479 |
| Median (latest) | 2.95347 | 2.34922 | 11.76931 |
| Huber | 2.64725 | 2.23556 | 9.60581 |
| Mean (first) | 2.90281 | 2.20287 | 11.91132 |
| Median (first) | 2.93384 | 2.30857 | 10.73642 |

### Payroll 2013–2024 · k jobs

| Policy | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven | 3/12 | 376.682 | 372.585 | -4.097 | 70.833 | 64.250 | 20,655.250 | 20,655.250 |
| Four | 6/12 | 472.492 | 1,095.292 | +622.800 | 72.750 | 72.250 | 20,324.000 | 109,406.439 |
| Four + mean (latest) | 1/12 | 401.280 | 400.210 | -1.069 | 65.458 | 63.708 | 20,655.250 | 20,655.250 |
| Four + median (latest) | 3/12 | 316.115 | 311.385 | -4.729 | 71.750 | 65.250 | 20,725.500 | 20,725.500 |
| Four + Huber | 6/12 | 472.423 | 479.008 | +6.584 | 71.719 | 71.219 | 20,324.000 | 20,316.181 |
| Four + mean (first) | 2/12 | 390.173 | 391.464 | +1.291 | 57.875 | 60.833 | 20,647.667 | 20,647.667 |
| Four + median (first) | 1/12 | 305.910 | 307.722 | +1.812 | 63.500 | 66.500 | 20,691.500 | 20,691.500 |
| Seven, bounded | 3/12 | 376.682 | 372.585 | -4.097 | 70.833 | 64.250 | 20,655.250 | 20,655.250 |
| Seven, averaged | 3/12 | 374.226 | 333.687 | -40.539 | 61.958 | 62.708 | 20,655.250 | 20,693.302 |
| Four, 23 months | 4/12 | 1,097.874 | 1,095.023 | -2.850 | 72.750 | 70.750 | 109,406.439 | 109,406.439 |
| Four, bounded | 6/12 | 472.492 | 495.566 | +23.074 | 72.750 | 72.250 | 20,324.000 | 23,046.000 |

| Standalone model | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 452.924 | 77.500 | 23,046.000 |
| Two-month mean | 471.844 | 70.750 | 20,324.000 |
| AR(1) | 806.945 | 102.761 | 67,422.930 |
| Two-lag Ridge | 1,137.279 | 97.143 | 109,406.439 |
| Mean (latest) | 397.104 | 62.292 | 20,655.250 |
| Median (latest) | 309.844 | 60.250 | 20,725.500 |
| Huber | 486.804 | 77.857 | 20,316.181 |
| Mean (first) | 388.444 | 60.833 | 20,647.667 |
| Median (first) | 305.910 | 63.500 | 20,691.500 |

### Payroll 2013–2024 excluding 2020 from scoring · k jobs

| Policy | Differ | Orig. MAE | Ref. MAE | Gap | Orig. median | Ref. median | Orig. worst | Ref. worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven | 3/11 | 93.597 | 89.128 | -4.469 | 58.125 | 58.125 | 446.000 | 446.000 |
| Four | 5/11 | 100.938 | 98.378 | -2.560 | 69.582 | 66.500 | 708.000 | 708.000 |
| Four + mean (latest) | 1/11 | 120.431 | 119.265 | -1.167 | 58.667 | 58.125 | 1,710.333 | 1,710.333 |
| Four + median (latest) | 3/11 | 94.792 | 89.633 | -5.159 | 59.000 | 59.000 | 446.000 | 446.000 |
| Four + Huber | 5/11 | 100.863 | 98.222 | -2.642 | 68.326 | 66.500 | 708.000 | 708.000 |
| Four + mean (first) | 2/11 | 111.076 | 112.484 | +1.408 | 51.875 | 55.875 | 1,662.917 | 1,662.917 |
| Four + median (first) | 1/11 | 82.508 | 84.485 | +1.977 | 59.500 | 62.000 | 407.500 | 407.500 |
| Seven, bounded | 3/11 | 93.597 | 89.128 | -4.469 | 58.125 | 58.125 | 446.000 | 446.000 |
| Seven, averaged | 3/11 | 90.918 | 89.152 | -1.766 | 57.625 | 57.866 | 426.229 | 426.229 |
| Four, 23 months | 4/11 | 101.195 | 98.085 | -3.109 | 68.289 | 66.500 | 708.000 | 708.000 |
| Four, bounded | 5/11 | 100.938 | 98.378 | -2.560 | 69.582 | 66.500 | 708.000 | 708.000 |

| Standalone model | MAE | Median absolute error | Worst absolute error |
| --- | ---: | ---: | ---: |
| Persistence | 106.106 | 71.000 | 708.000 |
| Two-month mean | 100.231 | 66.000 | 705.500 |
| AR(1) | 134.856 | 96.695 | 883.331 |
| Two-lag Ridge | 144.182 | 88.575 | 968.187 |
| Mean (latest) | 115.876 | 58.667 | 1,710.333 |
| Median (latest) | 87.951 | 56.000 | 446.000 |
| Huber | 106.727 | 71.195 | 786.898 |
| Mean (first) | 109.190 | 57.125 | 1,662.917 |
| Median (first) | 82.508 | 59.500 | 407.500 |
