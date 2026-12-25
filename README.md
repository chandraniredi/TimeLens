# TimeLens — Model Selection Stability in Economic Forecasting

**Chandra Niredi** · US industrial production and nonfarm payrolls · 1973–2024

[Research brief (PDF)](docs/TimeLens.pdf) · [Interactive explorer](docs/TimeLens.html) · [Study and results](research/README.md) · [Reproduction guide](REPRODUCING.md)

Government agencies revise economic data after publication. A forecaster looking back in January can therefore rebuild an old forecast using different numbers from the ones available when it was made. **Does that change which model wins validation, and does the new choice make better forecasts?**

For US industrial production in 1992–2003, updating historical inputs changed **3 of 12 annual choices** among seven forecasting rules. It reduced mean absolute error by **0.00749 percentage points**. The improvement in 2000 alone was larger than the net gain. Excluding that year from scoring reversed the result.

## Explore the findings

After extracting the project, open [docs/TimeLens.html](docs/TimeLens.html) in a browser. All eight views work offline without installing Python. On GitHub, download the HTML file before opening it.

* **Model selection** shows the annual choices, forecasts and subsequent errors.
* **Stability** lets you remove a month from a validation window or change the candidate models. Try removing January 1998 from the January 2000 decision.
* **43-year replay** shows the full series. Select **Show 2009** to see how both procedures chose the same model and missed a better alternative.

## How the comparison works

Each January, two procedures rank the same models on 24 months of past forecasts. Both score each forecast against the first published estimate of growth.

|Procedure|Inputs for each historical forecast|
|-|-|
|Original|Only estimates available on the historical forecast date|
|Refreshed|The most recent of the first three estimates available by the January decision date|

Each procedure selects one rule for the next twelve months. The fitted models update monthly. Both procedures receive the same operational forecast for each candidate, so their subsequent errors can differ only when they choose different rules.

## Why the candidate models matter

The table reports mean absolute error (MAE) in percentage points of monthly industrial production growth. The gap is refreshed MAE minus original MAE. Negative values favor refreshing.

|Candidate set, 1992–2003|Annual choices that differed|Original MAE|Refreshed MAE|Gap|
|-|-:|-:|-:|-:|
|Seven rules, primary comparison|3/12|0.37045|0.36296|−0.00749|
|Four rules|5/12|0.36966|0.37563|+0.00598|

The four rules are persistence, the two-month mean, a first-order autoregression and Ridge regression. The seven-rule set adds the 12-month mean, the 12-month median and Huber regression. With four rules, the refreshed procedure had higher error on exactly the same 144 outcomes.

[Evaluation plan](research/PLAN.md) · [Annual choices](research/decisions.csv) · [Full comparison tables](research/TABLES.md)

## What explains the result?

**One score entered two decisions.** In January 2000, a strong forecast for January 1998 helped the autoregression beat the trailing mean. Omitting that score from the 2000 ranking alone changed the twelve-year gap to +0.00175 points. January 1998 also entered the 1999 ranking. Omitting it from both rankings gave −0.00273 points. All 144 outcomes remained in the evaluation. The [overlapping-window analysis](research/overlap.md) explains the difference.

**Changing the model list mattered more often than refreshing the data.** In the [1982–2024 replay](research/history/README.md), refreshing changed 11 of 43 January choices with seven candidates. Expanding the candidate set from four to seven changed 32 choices under original validation and 33 under refreshed validation.

**A fixed rule was competitive.** Monthly refitted Huber regression had an MAE of 0.35264 points in 1992–2003. In the 43-year replay, neither selection procedure beat Huber at any of the 25 January validation lengths from 12 to 36 months with four or seven candidates. One [five-rule comparison](research/stability/TABLES.md#comparing-all-eight-pools-with-huber) edged Huber by just 0.00000623 points.

These are retrospective results. The [primary comparison](research/PLAN.md) was specified before the industrial production models were scored. The overlapping windows, longer replay and fixed-rule comparisons reuse historical observations. Huber was selected as a benchmark after examining the results. Its lower error here does not establish that it will outperform selection elsewhere.

## Payroll study

The [payroll study](REPORT.md) motivated the industrial production comparison. From 2013 to 2024, the original four-rule procedures disagreed in six annual decisions. Refreshing helped in three years and hurt in three. A single extreme Ridge forecast in May 2020 determined the direction of the overall error gap. [Bounding the forecasts](research/TABLES.md) left the model choices intact and reduced the gap from 622,800 to 23,074 jobs.

## Reproduce and open the offline explorer

The project includes the input extracts. Python 3.10 or later is required to rerun the analysis. A full run can take several minutes, including 512 simulations of possible rounding errors in early index levels.

**Windows PowerShell**

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe verify.py
if ($LASTEXITCODE -eq 0) { Start-Process .\\reproduced\\TimeLens.html }
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python verify.py
```

The verifier checks the source extracts and saved tables, runs the tests and rebuilds the explorer as `reproduced/TimeLens.html`. The [reproduction guide](REPRODUCING.md) describes the reference environment and individual checks.

## Navigate the evidence

|Question|Where to look|
|-|-|
|What was available at each forecast date?|[Industrial production inputs](research/SOURCES.md) · [Payroll release ledger](extension/ledger.csv)|
|How were models fitted and selected?|[Regression and selection code](src/robust.py) · [Independent implementation](src/test_transfer.py)|
|Which revisions changed the outcome?|[Timing experiments](research/diagnostics/README.md) · [Revision influence](research/diagnostics/TABLES.md)|
|How stable were the rankings?|[Decision-level checks](research/stability/README.md) · [January 2000 scores](research/stability/trace.csv)|
|How can I verify the payroll calculations?|[Payroll protocol](PROTOCOL.md) · [Source audit](data/SOURCES.md) · [Reproduction guide](REPRODUCING.md)|
|How should I cite the study?|[Citation](CITATION.cff) · [Sources and reuse](SOURCES.md)|


