# Reproducing TimeLens

The archive includes the data, analysis code, reference results and two ways to inspect them without running Python. Open the [research brief](docs/TimeLens.pdf) or [interactive explorer](docs/TimeLens.html) directly from the extracted folder.

## Run the analysis

Use the [installation commands](README.md#reproduce-and-open-the-offline-explorer) for your operating system. Run the following commands from the project root in the environment containing the dependencies.

```sh
python verify.py
```

The verification process runs offline and can take several minutes. It stops on a failed check and writes regenerated results to `reproduced/`. A successful run ends with the location of the rebuilt `TimeLens.html`. The tests compare the included HTML with a fresh build.

The reference environment uses Python 3.12 and NumPy 2.3.5. For the specific Python package versions used in that environment, install `requirements-reference.txt` instead of `requirements.txt`. The broader requirements support newer Python installations. The only random experiment is a rounding sensitivity check with a fixed seed.

## What the verifier checks

| Step | Check | Reference |
|---|---|---|
| Source timing | Each historical estimate enters the forecast only after its recorded availability time. Tests perturb later values to check earlier forecasts. | [Payroll sources](data/SOURCES.md) · [Production sources](research/SOURCES.md) |
| Payroll forecasts | A second implementation reconstructs inputs and fits the regressions using a separate least-squares calculation. | [Payroll study](REPORT.md) · [Reference code](src/reference.py) |
| Production forecasts | An independent calculation checks 5,040 predictions and 24 annual decisions on the primary panel. | [Cross-check](src/test_transfer.py) |
| Study results | Recomputed CSV rows are compared field by field with stored results. Reference tables are regenerated from the saved CSVs. | [Main tables](research/TABLES.md) · [Diagnostics](research/diagnostics/TABLES.md) |
| Sensitivity | The verifier recomputes the long history, model sets, validation schedules, omissions and 512 rounding simulations. | [Long history](research/history/TABLES.md) · [Stability](research/stability/TABLES.md) |

Numerical comparisons in `verify.py` use an absolute tolerance of 10⁻⁸ and a relative tolerance of 10⁻¹². Different numerical libraries can produce slightly different final digits. Checksums identify the archived files, including the study plans. They cannot establish which version of a report an individual forecaster received.

## Development history

The [payroll feasibility study](DESIGN.md) informed the [payroll evaluation](PROTOCOL.md). Its findings then informed the [industrial production plan](research/PLAN.md). The payroll outcomes were already known at that stage. The primary industrial production comparison was specified before its model scores were computed. These are retrospective studies.

The plans describe the study designs in their published form. The primary comparison counts annual disagreements and estimates the subsequent difference in mean absolute error. The additional analyses identify which years, revisions, windows and candidate models account for that difference. They reuse the same observations.

## Payroll reconstruction

The first [source check](src/audit.py) reconciles 324 estimates against 110 reports. The [extended audit](src/extended_audit.py) incorporates 144 additional reports and checks the two overlapping publication dates. The [ledger](extension/ledger.csv) records three estimates for each of 252 months. Several historical releases have documented [timing exceptions](data/SOURCES.md).

At each forecast origin, [the forecasting code](src/operational.py) filters the ledger before fitting and records a hash of the eligible rows. The [scoring code](src/evaluate.py) writes forecasts before joining outcomes. The two implementations share the archive, so agreement cannot rule out a common transcription error.

The [SQL example](sql/observations.sql) illustrates a cutoff query for the archived estimates. Its key allows only one issue for each numbered release and month. A correction under the same release number would require its own issue identifier and timestamp to preserve both publications. The payroll replay uses the CSV ledger and the documented May 2020 convention.

## Industrial production

The primary example is `reproduced/research/total_1992/`. Each panel has four files.

| File | Contents |
|---|---|
| `releases.csv` | Three estimates per observation month and their publication dates |
| `forecasts.csv` | Forecasts available for each candidate at each monthly origin |
| `validation.csv` | Historical predictions used in the annual rankings |
| `deployed.csv` | Monthly forecasts from the rule chosen by each procedure |

The main regression solver uses iteratively reweighted least squares for Huber regression. The second implementation reconstructs growth within each report, solves the linear models in the original units and checks Huber fits using clipped residuals. For seven rules, the comparison covers 144 operational forecasts plus 24 validation forecasts for each of two procedures in each of 12 years.

## Exploratory diagnostics

The [timing experiments](research/diagnostics/README.md) separate updates to training examples from updates to the inputs used for validation. The [diagnostic tables](research/diagnostics/TABLES.md) also cover fixed benchmarks, the decision calendar and the effects of individual revisions. The calculations reuse predictions only when the forecast origin and information cutoffs imply the same available estimates. Tests compare the cached predictions with direct calculations.

## Long history and rounding checks

The [43-year analysis](research/history/README.md) adds 40 annual rows of index levels and 121 publication dates. Continuous training begins in 1973. The restarted comparisons begin nine years before each scoring period. The simulations perturb early rounded levels and recompute forecasts. They describe sensitivity to a specific rounding model. They are not confidence intervals.

## Selection stability

The [stability tables](research/stability/TABLES.md) compare eight candidate sets and 300 decision schedules. In [january.csv](research/stability/january.csv), each row identifies the scoring period, validation length and decision year. The columns ending in 4 and 7 correspond to the two main candidate sets.

[Omissions](research/stability/omissions.csv) remove one validation score while retaining all 144 forward outcomes. The [joint omission analysis](research/overlap.md) removes a given month from every ranking in which it appears. Both calculations keep model fits fixed. By contrast, [yearly exclusions](research/stability/yearly.csv) keep decisions fixed and omit 12 months from the 516 scored outcomes.

## Individual checks

These optional commands isolate particular parts of the calculation. Only the last one requires Node.js.

| Command | Purpose |
|---|---|
| `python -m unittest discover -s src -v` | Run the test suite with individual test names |
| `python src/study_data.py` | Check panel sizes and publication dates |
| `python src/study.py` | Regenerate the six study panels |
| `python src/revision_study.py` | Recompute the timing, benchmark and influence diagnostics |
| `python src/long_history.py` | Recompute continuous and restarted histories and rounding sensitivity |
| `python src/stability.py` | Recompute the stability results |
| `python src/overlap.py` | Print the four January 1998 comparisons and partial-weight sensitivity |
| `python src/explorer.py` | Build the explorer from the saved tables |
| `node explorer/check.js` | Check the rebuilt explorer’s data and controls after the HTML build |

The JavaScript checks exercise all eight views with a simulated document. The [verification workflow](.github/workflows/verify.yml) also checks selected desktop and mobile views in Chrome.
