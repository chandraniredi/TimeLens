# Stability checks

Read the [design and interpretation](README.md). These comparisons reuse historical US industrial production. MAE is in percentage points. Negative gaps favor refreshing.

## Single validation omissions

8 of 288 [one-score omissions](omissions.csv) reverse the primary gap. Removing only the oldest score changes the sign in 1 of 12 decisions. All 144 forward months stay in the score.

| Decision | Removed score | Original | Refreshed | 12-year gap |
| --- | ---: | ---: | ---: | ---: |
| 2000 | 1998-01 | mean12 | mean12 | +0.00175 |
| 2000 | 1998-02 | mean12 | mean12 | +0.00175 |
| 2000 | 1998-06 | mean12 | mean12 | +0.00175 |
| 2000 | 1998-07 | mean12 | mean12 | +0.00175 |
| 2000 | 1998-08 | ridge2 | ridge2 | +0.00175 |
| 2000 | 1998-09 | ar1 | ar1 | +0.00175 |
| 2000 | 1999-04 | mean12 | mean12 | +0.00175 |
| 2003 | 2001-08 | ridge2 | persistence | +0.00457 |

## January 2000 ranking

The four columns after Rule show validation MAE. The final column is the [forward MAE](trace.csv) in 2000 if that rule is selected.

| Rule | Original 24 | Refreshed 24 | Original 23 | Refreshed 23 | Forward |
| --- | ---: | ---: | ---: | ---: | ---: |
| persistence | 0.49146 | 0.46995 | 0.49271 | 0.47989 | 0.30615 |
| mean2 | 0.43992 | 0.40442 | 0.43116 | 0.40303 | 0.34792 |
| ar1 | 0.37222 | 0.34058 | 0.37427 | 0.34570 | 0.27475 |
| ridge2 | 0.36836 | 0.34261 | 0.36700 | 0.34538 | 0.28502 |
| mean12 | 0.35685 | 0.34263 | 0.35338 | 0.34002 | 0.38564 |
| median12 | 0.37179 | 0.37623 | 0.36961 | 0.37646 | 0.37181 |
| huber | 0.36939 | 0.34256 | 0.36832 | 0.34529 | 0.28490 |

## Candidate sets

The baseline includes persistence, the two-month mean, AR(1) and Ridge. Each January ranking uses 24 months. Each pair of columns shows the number of disagreements and the [refreshed minus original gap](pools.csv).

| Added | 1992–2003 | Gap | 1982–2024 | Gap |
| --- | ---: | ---: | ---: | ---: |
| none | 5 | +0.00598 | 12 | +0.00695 |
| mean12 | 4 | -0.00492 | 10 | -0.00562 |
| median12 | 6 | +0.00511 | 11 | -0.00627 |
| huber | 3 | +0.00593 | 10 | +0.00580 |
| mean12+median12 | 4 | -0.00688 | 9 | -0.00529 |
| mean12+huber | 3 | -0.00553 | 11 | -0.00800 |
| median12+huber | 4 | -0.00094 | 12 | -0.00609 |
| mean12+median12+huber | 3 | -0.00749 | 11 | -0.00747 |

## One extra validation month

The counts compare January winners at adjacent validation lengths from 12 to 36 months. Each [comparison](january.csv) holds the year, policy and pool fixed.

| Period | Rules | Pairs | Original changes | Refreshed changes |
| --- | ---: | ---: | ---: | ---: |
| 1992–2003 | 4 | 288 | 30 | 32 |
| 1992–2003 | 7 | 288 | 48 | 50 |
| 1982–2024 | 4 | 1032 | 85 | 82 |
| 1982–2024 | 7 | 1032 | 164 | 146 |

## Schedule sensitivity

Each row covers [300 schedules](schedules.csv). The last column drops 2000 from primary scoring or 1991 and 2000 from continuous scoring. Choices stay fixed.

| Period | Rules | Lower | Higher | Ties | Lower after omissions |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1992–2003 | 4 | 118 | 173 | 9 | 113 |
| 1992–2003 | 7 | 120 | 179 | 1 | 88 |
| 1982–2024 | 4 | 109 | 191 | 0 | 109 |
| 1982–2024 | 7 | 226 | 74 | 0 | 206 |

## Fixed rules versus January selection

The [fixed rules](benchmarks.csv) face the same targets. The best width is identified retrospectively. The final column counts strict MAE wins over Huber among 25 January schedules.

| Period | Policy | Huber | Median | Best width | Best MAE | Wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1992–2003 | original4 | 0.35264 | 0.36933 | 34 | 0.35479 | 0 |
| 1992–2003 | refreshed4 | 0.35264 | 0.36933 | 36 | 0.35393 | 0 |
| 1992–2003 | original7 | 0.35264 | 0.36933 | 32 | 0.35699 | 0 |
| 1992–2003 | refreshed7 | 0.35264 | 0.36933 | 30 | 0.35262 | 1 |
| 1982–2024 | original4 | 0.49634 | 0.49847 | 36 | 0.50238 | 0 |
| 1982–2024 | refreshed4 | 0.49634 | 0.49847 | 33 | 0.50284 | 0 |
| 1982–2024 | original7 | 0.49634 | 0.49847 | 20 | 0.49661 | 0 |
| 1982–2024 | refreshed7 | 0.49634 | 0.49847 | 24 | 0.49884 | 0 |

## Comparing all eight pools with Huber

1982–2024, January, 24 months only. Fixed Huber MAE is 0.49633871 pp. More digits distinguish a near tie. Negative differences favor selection.

| Added to core | Original | Refreshed | Original − Huber | Refreshed − Huber |
| --- | ---: | ---: | ---: | ---: |
| none | 0.50342061 | 0.51037189 | +0.00708190 | +0.01403318 |
| mean12 | 0.50896138 | 0.50334634 | +0.01262268 | +0.00700763 |
| median12 | 0.50260297 | 0.49633248 | +0.00626426 | -0.00000623 |
| huber | 0.50040578 | 0.50620578 | +0.00406707 | +0.00986707 |
| mean12+median12 | 0.50588737 | 0.50059787 | +0.00954866 | +0.00425916 |
| mean12+huber | 0.50788446 | 0.49988508 | +0.01154575 | +0.00354637 |
| median12+huber | 0.50274048 | 0.49664568 | +0.00640177 | +0.00030697 |
| mean12+median12+huber | 0.50631376 | 0.49884218 | +0.00997505 | +0.00250347 |

## What if the selectors agree?

Seven rules, same January schedule. The first row includes all 516 months. Each remaining row omits 12 months only from scoring, keeping all fits and choices. The [annual errors](yearly.csv) include the year itself. Differences use unrounded values. The benchmark and the 2009 example were identified in hindsight.

| Year omitted | Original | Refreshed | Huber | Original − Huber | Refreshed − Huber | Refreshed − original |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.50631 | 0.49884 | 0.49634 | +0.00998 | +0.00250 | -0.00747 |
| 1982 | 0.49661 | 0.48896 | 0.48937 | +0.00724 | -0.00041 | -0.00765 |
| 1983 | 0.50522 | 0.49704 | 0.49593 | +0.00930 | +0.00111 | -0.00819 |
| 1984 | 0.50639 | 0.49874 | 0.49605 | +0.01034 | +0.00269 | -0.00765 |
| 1985 | 0.51145 | 0.50380 | 0.50120 | +0.01025 | +0.00261 | -0.00765 |
| 1986 | 0.51002 | 0.50237 | 0.50012 | +0.00990 | +0.00225 | -0.00765 |
| 1987 | 0.51150 | 0.50383 | 0.50122 | +0.01027 | +0.00261 | -0.00767 |
| 1988 | 0.51379 | 0.50637 | 0.50349 | +0.01030 | +0.00288 | -0.00742 |
| 1989 | 0.51163 | 0.50398 | 0.50069 | +0.01093 | +0.00328 | -0.00765 |
| 1990 | 0.50210 | 0.49445 | 0.49201 | +0.01009 | +0.00244 | -0.00765 |
| 1991 | 0.50762 | 0.50567 | 0.50263 | +0.00499 | +0.00304 | -0.00195 |
| 1992 | 0.50787 | 0.50022 | 0.49826 | +0.00961 | +0.00196 | -0.00765 |
| 1993 | 0.51272 | 0.50508 | 0.50251 | +0.01021 | +0.00256 | -0.00765 |
| 1994 | 0.51263 | 0.50457 | 0.50242 | +0.01021 | +0.00215 | -0.00807 |
| 1995 | 0.50945 | 0.50180 | 0.49982 | +0.00963 | +0.00198 | -0.00765 |
| 1996 | 0.50606 | 0.49841 | 0.49465 | +0.01142 | +0.00377 | -0.00765 |
| 1997 | 0.51230 | 0.50465 | 0.50094 | +0.01136 | +0.00371 | -0.00765 |
| 1998 | 0.50609 | 0.49844 | 0.49610 | +0.00999 | +0.00234 | -0.00765 |
| 1999 | 0.51310 | 0.50601 | 0.50250 | +0.01060 | +0.00351 | -0.00709 |
| 2000 | 0.50919 | 0.50383 | 0.50127 | +0.00792 | +0.00256 | -0.00535 |
| 2001 | 0.50771 | 0.50006 | 0.49750 | +0.01021 | +0.00256 | -0.00765 |
| 2002 | 0.51015 | 0.50279 | 0.50026 | +0.00989 | +0.00254 | -0.00735 |
| 2003 | 0.51002 | 0.50162 | 0.50003 | +0.00999 | +0.00158 | -0.00840 |
| 2004 | 0.50745 | 0.49980 | 0.49724 | +0.01021 | +0.00256 | -0.00765 |
| 2005 | 0.50770 | 0.50005 | 0.49635 | +0.01134 | +0.00369 | -0.00765 |
| 2006 | 0.50926 | 0.50161 | 0.49838 | +0.01088 | +0.00323 | -0.00765 |
| 2007 | 0.50961 | 0.50196 | 0.49881 | +0.01080 | +0.00315 | -0.00765 |
| 2008 | 0.49853 | 0.49088 | 0.48570 | +0.01283 | +0.00518 | -0.00765 |
| 2009 | 0.49419 | 0.48654 | 0.49577 | -0.00158 | -0.00923 | -0.00765 |
| 2010 | 0.50721 | 0.49964 | 0.49708 | +0.01013 | +0.00256 | -0.00757 |
| 2011 | 0.50915 | 0.50150 | 0.49909 | +0.01006 | +0.00241 | -0.00765 |
| 2012 | 0.50749 | 0.49984 | 0.49615 | +0.01134 | +0.00369 | -0.00765 |
| 2013 | 0.50957 | 0.50192 | 0.49871 | +0.01086 | +0.00321 | -0.00765 |
| 2014 | 0.50643 | 0.49899 | 0.49450 | +0.01193 | +0.00449 | -0.00744 |
| 2015 | 0.50937 | 0.50172 | 0.50019 | +0.00918 | +0.00153 | -0.00765 |
| 2016 | 0.50513 | 0.49748 | 0.49394 | +0.01119 | +0.00354 | -0.00765 |
| 2017 | 0.50820 | 0.50055 | 0.49758 | +0.01061 | +0.00296 | -0.00765 |
| 2018 | 0.51154 | 0.50389 | 0.50129 | +0.01025 | +0.00260 | -0.00765 |
| 2019 | 0.50588 | 0.49823 | 0.49508 | +0.01080 | +0.00315 | -0.00765 |
| 2020 | 0.44720 | 0.43956 | 0.43651 | +0.01069 | +0.00304 | -0.00765 |
| 2021 | 0.49979 | 0.49214 | 0.48707 | +0.01272 | +0.00507 | -0.00765 |
| 2022 | 0.50653 | 0.49888 | 0.49661 | +0.00992 | +0.00227 | -0.00765 |
| 2023 | 0.51016 | 0.50251 | 0.50028 | +0.00988 | +0.00223 | -0.00765 |
| 2024 | 0.50746 | 0.49981 | 0.49725 | +0.01021 | +0.00256 | -0.00765 |
