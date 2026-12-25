# Payroll data sources and reconciliation

**Collection date · 18 December 2026**

The study uses the US Bureau of Labor Statistics (BLS) Current Employment Statistics series for total nonfarm payroll employment. Values are seasonally adjusted changes from the previous month, in thousands of jobs. Each of 252 observation months has three estimates. The [ledger](../extension/ledger.csv) links all 756 values to archived releases and records the assumed availability time of each estimate.

The BLS revisions table and the Employment Situation reports are two presentations of the same statistics. Their agreement checks transcription and arithmetic. It provides no independent measure of survey accuracy.

## Revisions table

The [BLS revisions table](https://www.bls.gov/web/empsit/cesnaicsrev.htm) lists payroll revisions since 1979. The two extracts retain the six seasonally adjusted columns in published order, excluding annual averages and unadjusted values. The first three columns contain the estimates and the remaining three contain pairwise differences.

| Observation months | Monthly rows | Revisions | Report extracts |
|---|---:|---|---|
| January 2004–December 2012 | 108 | [revisions.csv](revisions.csv) | [reports.csv](reports.csv) |
| January 2013–December 2024 | 144 | [extension_revisions.csv](extension_revisions.csv) | [extension_reports.csv](extension_reports.csv) |

The audit recomputes each difference and checks all three estimates against the [archived Employment Situation reports](https://www.bls.gov/bls/news-release/empsit.htm). One printed difference requires a [documented exception](#one-discrepancy-in-a-derived-field).

## Archived Employment Situation reports

The [CES vintage documentation](https://www.bls.gov/web/empsit/cesvininfo.htm) dates the start of the full tables to estimates for May 2003. The development sample begins in the first full calendar year after that date.

The initial 110 reports run from [6 February 2004](https://www.bls.gov/news.release/archives/empsit_02062004.pdf) through [8 March 2013](https://www.bls.gov/news.release/archives/empsit_03082013.pdf). Each row records the PDF address, the 08:30 Eastern embargo zone, the next scheduled publication date and page numbers counted from one. All 109 transitions within the initial extract match the announced dates.

In the column names, `t` denotes the newest payroll reference month in that report. The lagged months refer to the same publication. The calculation uses the **Total nonfarm** row and excludes the separate series for women employees.

- **First 72 reports.** The last four consecutive seasonally adjusted levels in Table B-1 yield three monthly changes by subtraction. Both levels for each change come from the same publication. The year-ago column is excluded.
- **From the [5 February 2010 redesign](https://www.bls.gov/news.release/archives/empsit_02052010.pdf).** Table B-1 provides three consecutive levels, enough to calculate the newest two changes. Summary Table B supplies the oldest change and provides a cross-check on the other two. The most recent change also matches the change printed in Table B-1. Empty fields indicate columns unnecessary for that extraction method.

Of the 324 development estimates, 286 come from differences in Table B-1 levels and 38 directly from Summary Table B. The [2 July 2010](https://www.bls.gov/news.release/archives/empsit_07022010.pdf#page=5) and [6 August 2010](https://www.bls.gov/news.release/archives/empsit_08062010.pdf#page=5) reports illustrate how the same reference month appears in successive publications.

On 7 December 2012 the [HTML release](https://www.bls.gov/news.release/archives/empsit_12072012.htm) labels the time EDT. The [PDF](https://www.bls.gov/news.release/archives/empsit_12072012.pdf) and [preceding announcement](https://www.bls.gov/news.release/archives/empsit_11022012.htm) support EST, consistent with New York civil time. The audit uses EST. A separate notice about women employees does not affect the total nonfarm series.

## Evaluation period and calendar exceptions

The last two development reports complete the 2012 revisions and supply three early evaluation values, the first two estimates for January 2013 and the first for February. The 144 additional reports run from [5 April 2013](https://www.bls.gov/news.release/archives/empsit_04052013.pdf#page=5) to [7 March 2025](https://www.bls.gov/news.release/archives/empsit_03072025.pdf#page=5). The final two publications complete the December 2024 revisions. No 2025 observation enters the evaluation.

For these reports, the last three monthly columns in the first **Total nonfarm** row of Summary Table B provide the changes. The extraction excludes the year-ago comparison and the later row of three-month averages. The audit checks the reference month, publication date, printed embargo zone and next scheduled release. When the zone is printed as ET, the ledger uses New York civil time.

- **October 2013.** The [6 September report, page 3](https://www.bls.gov/news.release/archives/empsit_09062013.pdf#page=3) announced 4 October. The [22 October report, page 3](https://www.bls.gov/news.release/archives/empsit_10222013.pdf#page=3) documents the shutdown delay and revised November schedule. The replay uses 22 October.
- **May 2020.** The [8 May report, pages 1 and 8](https://www.bls.gov/news.release/archives/empsit_05082020.pdf) carries a correction dated 11 May. The [timing amendment](../PROTOCOL.md#timing-amendment-after-source-audit-before-computing-extension-errors) assigns 08:30 Eastern on 12 May as a conservative availability bound for February’s third, March’s second and April’s first estimates. The separate September reissue notice concerns household tables.

### One discrepancy in a derived field

For September 2023, the [revisions table](https://www.bls.gov/web/empsit/cesnaicsrev.htm) gives estimates of 336, 297 and 262 thousand jobs. It reports a third-minus-second difference of −34. Subtraction gives **−35**, consistent with the [8 December report, page 3](https://www.bls.gov/news.release/archives/empsit_12082023.pdf#page=3). The extract preserves the original cell. The audit accepts only this specific discrepancy and checks all three estimates independently against their corresponding reports. No model uses the printed difference.

## Scope limits

The archive includes numerical extracts and source links. File checksums cover the extracts. The offline audit cannot authenticate the original PDF bytes, recover undocumented corrections or establish when a particular forecaster received a release. The study uses no independent cross-check against [Philadelphia Fed EMPLOY](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/employ), which has its own vintage calendar.

The forecast code restricts each fit to eligible observations. A separate audit reads the full archive before the replay and can stop the run if a later record is corrupt. The study covers the first three estimates and excludes later annual benchmark revisions.

The calendar assumes one new payroll observation per monthly release. On [16 December 2025](https://www.bls.gov/news.release/archives/empsit_12162025.htm), BLS published initial establishment estimates for October and November together. That case falls outside the sample and illustrates why a fixed one-month shift cannot reconstruct every release schedule.
