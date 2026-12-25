# Validation and influence diagnostics

**Exploratory.** These calculations followed the [original evaluation](../README.md). They use the same outcomes. Each panel contains 144 monthly targets. The units are percentage points of industrial production growth or thousands of jobs. Lower MAE is better. See [the methods](README.md) and [the annual decisions](choices.csv) for definitions.

## Total 1992–2003 · pp

Each row compares with original validation. Conditional gaps average only months in which the two selectors chose different rules. The monthly update also changes deployment, so its conditional gap is omitted.

| Policy | Switches | MAE | Gap | Conditional gap | Better / worse / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 0 | 0.37045 | +0.00000 | — | 0 / 0 / 144 |
| Training only | 1 | 0.36603 | -0.00442 | -0.05301 | 6 / 6 / 132 |
| Validation inputs only | 3 | 0.36296 | -0.00749 | -0.02996 | 23 / 13 / 108 |
| Joint refresh | 3 | 0.36296 | -0.00749 | -0.02996 | 23 / 13 / 108 |
| Inputs through label release | 3 | 0.37318 | +0.00273 | +0.01092 | 19 / 17 / 108 |
| Training + inputs through label¹ | 3 | 0.37318 | +0.00273 | +0.01092 | 19 / 17 / 108 |
| Monthly update² | 1 | 0.36662 | -0.00383 | — | 28 / 32 / 84 |

Interaction (joint gap minus both separate gaps) = **+0.00442**. ¹ Training uses revisions available by January. Validation inputs are updated through the target’s first release. ² Training uses revisions available at each fit during validation and deployment.

| Forecast | MAE | Median absolute error | Worst absolute error | Minus refreshed MAE |
| --- | ---: | ---: | ---: | ---: |
| Original selector | 0.37045 | 0.31635 | 1.53275 | +0.00749 |
| Refreshed selector | 0.36296 | 0.31488 | 1.53275 | +0.00000 |
| Persistence | 0.43888 | 0.33732 | 2.25351 | +0.07592 |
| Two-month mean | 0.39662 | 0.34525 | 2.50549 | +0.03367 |
| AR(1) | 0.36311 | 0.28110 | 1.74863 | +0.00016 |
| Two-lag Ridge | 0.35365 | 0.27376 | 1.89268 | -0.00931 |
| Mean (latest) | 0.36985 | 0.33191 | 1.53275 | +0.00689 |
| Median (latest) | 0.37744 | 0.33866 | 1.29799 | +0.01448 |
| Huber | 0.35264 | 0.26801 | 1.83457 | -0.01031 |
| Mean of seven | 0.35862 | 0.26697 | 1.86652 | -0.00434 |
| Median of seven | 0.35319 | 0.28112 | 1.83457 | -0.00977 |
| Expanding mean | 0.36673 | 0.27006 | 1.41887 | +0.00378 |

## Total 2013–2024 · pp

Each row compares with original validation. Conditional gaps average only months in which the two selectors chose different rules. The monthly update also changes deployment, so its conditional gap is omitted.

| Policy | Switches | MAE | Gap | Conditional gap | Better / worse / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 0 | 0.66020 | +0.00000 | — | 0 / 0 / 144 |
| Training only | 0 | 0.66020 | +0.00000 | — | 0 / 0 / 144 |
| Validation inputs only | 3 | 0.65925 | -0.00096 | -0.00382 | 18 / 18 / 108 |
| Joint refresh | 1 | 0.65946 | -0.00074 | -0.00892 | 5 / 7 / 132 |
| Inputs through label release | 1 | 0.65946 | -0.00074 | -0.00892 | 5 / 7 / 132 |
| Training + inputs through label¹ | 1 | 0.65946 | -0.00074 | -0.00892 | 5 / 7 / 132 |
| Monthly update² | 0 | 0.65932 | -0.00088 | — | 28 / 20 / 96 |

Interaction (joint gap minus both separate gaps) = **+0.00021**. ¹ Training uses revisions available by January. Validation inputs are updated through the target’s first release. ² Training uses revisions available at each fit during validation and deployment.

| Forecast | MAE | Median absolute error | Worst absolute error | Minus refreshed MAE |
| --- | ---: | ---: | ---: | ---: |
| Original selector | 0.66020 | 0.39129 | 11.58580 | +0.00074 |
| Refreshed selector | 0.65946 | 0.39080 | 11.58580 | +0.00000 |
| Persistence | 0.90866 | 0.63721 | 12.63680 | +0.24920 |
| Two-month mean | 0.83553 | 0.50867 | 10.98305 | +0.17607 |
| AR(1) | 0.69232 | 0.40995 | 11.01369 | +0.03286 |
| Two-lag Ridge | 0.69603 | 0.39923 | 11.20418 | +0.03657 |
| Mean (latest) | 0.68469 | 0.39490 | 10.78818 | +0.02523 |
| Median (latest) | 0.63900 | 0.37609 | 10.94235 | -0.02045 |
| Huber | 0.66739 | 0.41198 | 11.58580 | +0.00793 |
| Mean of seven | 0.68998 | 0.43891 | 10.02242 | +0.03052 |
| Median of seven | 0.68832 | 0.39896 | 10.94235 | +0.02886 |
| Expanding mean | 0.64718 | 0.41532 | 11.36208 | -0.01228 |

## Manufacturing 2013–2024 · pp

Each row compares with original validation. Conditional gaps average only months in which the two selectors chose different rules. The monthly update also changes deployment, so its conditional gap is omitted.

| Policy | Switches | MAE | Gap | Conditional gap | Better / worse / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 0 | 0.73547 | +0.00000 | — | 0 / 0 / 144 |
| Training only | 0 | 0.73547 | +0.00000 | — | 0 / 0 / 144 |
| Validation inputs only | 3 | 0.73065 | -0.00482 | -0.01929 | 20 / 16 / 108 |
| Joint refresh | 3 | 0.73065 | -0.00482 | -0.01929 | 20 / 16 / 108 |
| Inputs through label release | 3 | 0.73065 | -0.00482 | -0.01929 | 20 / 16 / 108 |
| Training + inputs through label¹ | 3 | 0.73065 | -0.00482 | -0.01929 | 20 / 16 / 108 |
| Monthly update² | 0 | 0.73423 | -0.00125 | — | 30 / 18 / 96 |

Interaction (joint gap minus both separate gaps) = **+0.00000**. ¹ Training uses revisions available by January. Validation inputs are updated through the target’s first release. ² Training uses revisions available at each fit during validation and deployment.

| Forecast | MAE | Median absolute error | Worst absolute error | Minus refreshed MAE |
| --- | ---: | ---: | ---: | ---: |
| Original selector | 0.73547 | 0.40101 | 13.99049 | +0.00482 |
| Refreshed selector | 0.73065 | 0.37940 | 13.99049 | +0.00000 |
| Persistence | 0.99729 | 0.62372 | 17.49332 | +0.26664 |
| Two-month mean | 0.95936 | 0.53272 | 13.39602 | +0.22871 |
| AR(1) | 0.77317 | 0.41048 | 15.48441 | +0.04252 |
| Two-lag Ridge | 0.79848 | 0.39920 | 15.06727 | +0.06783 |
| Mean (latest) | 0.74178 | 0.39778 | 13.16269 | +0.01113 |
| Median (latest) | 0.71031 | 0.37416 | 13.60879 | -0.02034 |
| Huber | 0.72477 | 0.44424 | 13.99049 | -0.00588 |
| Mean of seven | 0.76473 | 0.45265 | 12.14830 | +0.03408 |
| Median of seven | 0.77788 | 0.43033 | 13.39602 | +0.04723 |
| Expanding mean | 0.67892 | 0.40703 | 13.80987 | -0.05173 |

## Mining 2013–2024 · pp

Each row compares with original validation. Conditional gaps average only months in which the two selectors chose different rules. The monthly update also changes deployment, so its conditional gap is omitted.

| Policy | Switches | MAE | Gap | Conditional gap | Better / worse / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 0 | 1.23867 | +0.00000 | — | 0 / 0 / 144 |
| Training only | 1 | 1.23362 | -0.00506 | -0.06067 | 6 / 6 / 132 |
| Validation inputs only | 5 | 1.23248 | -0.00620 | -0.01487 | 30 / 30 / 84 |
| Joint refresh | 5 | 1.23248 | -0.00620 | -0.01487 | 30 / 30 / 84 |
| Inputs through label release | 5 | 1.23248 | -0.00620 | -0.01487 | 30 / 30 / 84 |
| Training + inputs through label¹ | 5 | 1.23248 | -0.00620 | -0.01487 | 30 / 30 / 84 |
| Monthly update² | 1 | 1.23066 | -0.00801 | — | 34 / 26 / 84 |

Interaction (joint gap minus both separate gaps) = **+0.00506**. ¹ Training uses revisions available by January. Validation inputs are updated through the target’s first release. ² Training uses revisions available at each fit during validation and deployment.

| Forecast | MAE | Median absolute error | Worst absolute error | Minus refreshed MAE |
| --- | ---: | ---: | ---: | ---: |
| Original selector | 1.23867 | 1.03934 | 6.73485 | +0.00620 |
| Refreshed selector | 1.23248 | 1.01966 | 6.73485 | +0.00000 |
| Persistence | 1.46098 | 1.01321 | 11.04201 | +0.22851 |
| Two-month mean | 1.34131 | 1.04078 | 7.32266 | +0.10883 |
| AR(1) | 1.17435 | 0.91955 | 6.73485 | -0.05813 |
| Two-lag Ridge | 1.20664 | 0.94590 | 6.80776 | -0.02584 |
| Mean (latest) | 1.23994 | 0.96107 | 6.88772 | +0.00746 |
| Median (latest) | 1.21684 | 0.96621 | 6.43716 | -0.01564 |
| Huber | 1.19224 | 0.91828 | 6.73557 | -0.04024 |
| Mean of seven | 1.16303 | 0.80972 | 7.36506 | -0.06944 |
| Median of seven | 1.16828 | 0.90382 | 6.80776 | -0.06419 |
| Expanding mean | 1.19651 | 0.96112 | 7.04018 | -0.03596 |

## Utilities 2013–2024 · pp

Each row compares with original validation. Conditional gaps average only months in which the two selectors chose different rules. The monthly update also changes deployment, so its conditional gap is omitted.

| Policy | Switches | MAE | Gap | Conditional gap | Better / worse / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 0 | 2.68075 | +0.00000 | — | 0 / 0 / 144 |
| Training only | 2 | 2.68153 | +0.00078 | +0.00470 | 11 / 13 / 120 |
| Validation inputs only | 5 | 2.69105 | +0.01030 | +0.02472 | 29 / 31 / 84 |
| Joint refresh | 4 | 2.69081 | +0.01007 | +0.03020 | 25 / 23 / 96 |
| Inputs through label release | 3 | 2.69235 | +0.01160 | +0.04640 | 18 / 18 / 108 |
| Training + inputs through label¹ | 3 | 2.69235 | +0.01160 | +0.04640 | 18 / 18 / 108 |
| Monthly update² | 2 | 2.69043 | +0.00968 | — | 63 / 81 / 0 |

Interaction (joint gap minus both separate gaps) = **-0.00102**. ¹ Training uses revisions available by January. Validation inputs are updated through the target’s first release. ² Training uses revisions available at each fit during validation and deployment.

| Forecast | MAE | Median absolute error | Worst absolute error | Minus refreshed MAE |
| --- | ---: | ---: | ---: | ---: |
| Original selector | 2.68075 | 2.31368 | 9.62569 | -0.01007 |
| Refreshed selector | 2.69081 | 2.26143 | 9.29624 | +0.00000 |
| Persistence | 4.68702 | 3.67724 | 18.78327 | +1.99621 |
| Two-month mean | 3.73690 | 3.04305 | 14.77553 | +1.04609 |
| AR(1) | 2.71627 | 2.25715 | 9.29624 | +0.02546 |
| Two-lag Ridge | 2.64156 | 2.26143 | 9.62569 | -0.04925 |
| Mean (latest) | 2.91703 | 2.16483 | 12.23479 | +0.22622 |
| Median (latest) | 2.95347 | 2.34922 | 11.76931 | +0.26266 |
| Huber | 2.64725 | 2.23556 | 9.60581 | -0.04356 |
| Mean of seven | 2.92788 | 2.33306 | 12.06368 | +0.23706 |
| Median of seven | 2.87022 | 2.23220 | 11.76931 | +0.17941 |
| Expanding mean | 2.82998 | 2.12708 | 11.45103 | +0.13916 |

## Payroll 2013–2024 · k jobs

Each row compares with original validation. Conditional gaps average only months in which the two selectors chose different rules. The monthly update also changes deployment, so its conditional gap is omitted.

| Policy | Switches | MAE | Gap | Conditional gap | Better / worse / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 0 | 376.682 | +0.000 | — | 0 / 0 / 144 |
| Training only | 0 | 376.682 | +0.000 | — | 0 / 0 / 144 |
| Validation inputs only | 3 | 372.585 | -4.097 | -16.387 | 25 / 11 / 108 |
| Joint refresh | 3 | 372.585 | -4.097 | -16.387 | 25 / 11 / 108 |
| Inputs through label release | 3 | 313.670 | -63.012 | -252.049 | 26 / 10 / 108 |
| Training + inputs through label¹ | 3 | 313.670 | -63.012 | -252.049 | 26 / 10 / 108 |
| Monthly update² | 0 | 376.682 | +0.000 | — | 0 / 0 / 144 |

Interaction (joint gap minus both separate gaps) = **+0.000**. ¹ Training uses revisions available by January. Validation inputs are updated through the target’s first release. ² Training uses revisions available at each fit during validation and deployment.

| Forecast | MAE | Median absolute error | Worst absolute error | Minus refreshed MAE |
| --- | ---: | ---: | ---: | ---: |
| Original selector | 376.682 | 70.833 | 20,655.250 | +4.097 |
| Refreshed selector | 372.585 | 64.250 | 20,655.250 | +0.000 |
| Persistence | 452.924 | 77.500 | 23,046.000 | +80.339 |
| Two-month mean | 471.844 | 70.750 | 20,324.000 | +99.259 |
| AR(1) | 806.945 | 102.761 | 67,422.930 | +434.360 |
| Two-lag Ridge | 1,137.279 | 97.143 | 109,406.439 | +764.694 |
| Mean (latest) | 397.104 | 62.292 | 20,655.250 | +24.519 |
| Median (latest) | 309.844 | 60.250 | 20,725.500 | -62.741 |
| Huber | 486.804 | 77.857 | 20,316.181 | +114.219 |
| Mean of seven | 533.038 | 60.596 | 33,267.685 | +160.453 |
| Median of seven | 396.894 | 68.326 | 20,316.181 | +24.309 |
| Expanding mean | 383.602 | 139.790 | 20,640.513 | +11.017 |

## Validation calendar · total production, 1992–2003

Of 300 overlapping scenarios, 120 favored refreshing, 179 favored original validation and 1 tied. The January decisions below use 12 full years. [All start months](calendar.csv) include partial first and last years for non-January decisions.

| Months | Switches | Original MAE | Refreshed MAE | Gap (pp) |
| --- | ---: | ---: | ---: | ---: |
| 12 | 4 | 0.37277 | 0.38395 | +0.01118 |
| 13 | 5 | 0.37277 | 0.38934 | +0.01657 |
| 14 | 4 | 0.37822 | 0.37715 | -0.00108 |
| 15 | 1 | 0.37364 | 0.38106 | +0.00741 |
| 16 | 3 | 0.37364 | 0.36790 | -0.00574 |
| 17 | 1 | 0.36953 | 0.36639 | -0.00314 |
| 18 | 2 | 0.36843 | 0.36806 | -0.00037 |
| 19 | 1 | 0.36953 | 0.36639 | -0.00314 |
| 20 | 2 | 0.36876 | 0.37003 | +0.00127 |
| 21 | 1 | 0.37469 | 0.37154 | -0.00314 |
| 22 | 1 | 0.36778 | 0.37086 | +0.00308 |
| 23 | 4 | 0.36526 | 0.37213 | +0.00688 |
| 24 | 3 | 0.37045 | 0.36296 | -0.00749 |
| 25 | 5 | 0.37031 | 0.36296 | -0.00736 |
| 26 | 5 | 0.36262 | 0.36306 | +0.00044 |
| 27 | 5 | 0.36458 | 0.36306 | -0.00152 |
| 28 | 4 | 0.36376 | 0.36360 | -0.00017 |
| 29 | 3 | 0.36361 | 0.35511 | -0.00849 |
| 30 | 3 | 0.36375 | 0.35262 | -0.01112 |
| 31 | 2 | 0.36063 | 0.36435 | +0.00372 |
| 32 | 5 | 0.35699 | 0.36884 | +0.01185 |
| 33 | 3 | 0.35828 | 0.36398 | +0.00570 |
| 34 | 2 | 0.35750 | 0.35994 | +0.00243 |
| 35 | 0 | 0.35956 | 0.35956 | +0.00000 |
| 36 | 1 | 0.36190 | 0.35956 | -0.00234 |

## Revision influence · total production, 1992–2003

Reversals occurred for 5 of 276 [single uses](local.csv) and 8 of 155 [distinct observation months](observations.csv). Rows below are the union of flagged months. Dates identify the predictor month.

| Month | Local reversal | Fixed deployment gap | Full replay gap | Full reversal |
| --- | ---: | ---: | ---: | ---: |
| 1997-10 | No | +0.003710 | +0.003710 | Yes |
| 1997-12 | Yes | -0.005530 | -0.005530 | No |
| 1998-01 | Yes | -0.006645 | -0.007395 | No |
| 1998-04 | Yes | +0.001750 | +0.001750 | Yes |
| 1998-08 | No | +0.001750 | +0.001750 | Yes |
| 1998-12 | No | +0.001750 | +0.002152 | Yes |
| 1999-02 | No | +0.001750 | +0.002799 | Yes |
| 1999-04 | No | +0.001750 | +0.001750 | Yes |
| 1999-07 | Yes | +0.001750 | +0.001750 | Yes |
| 1999-08 | No | +0.001750 | +0.001874 | Yes |
| 1999-09 | Yes | -0.006635 | -0.005879 | No |
