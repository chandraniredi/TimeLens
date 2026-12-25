# Industrial production input audit

The [evaluation plan](PLAN.md) specified the dates and required coverage
before production forecasts were scored. The audit checked the Federal
Reserve archive against those requirements.

## Coverage decision

Only total industrial production has a complete history for 1983–2003.
The [Federal Reserve Board G.17 file](https://www.federalreserve.gov/releases/g17/Current/ipdisk/revh_sa.txt)
contains initial estimates for manufacturing (SIC) from August 1990 and
for mining and electric and gas utilities from November 2002. **Three
early sector histories are therefore unavailable.** The dates and nine-year
training period remain the same for every series. Total production and all
three sectors cover the later 2004–2024 history.

The [revision archive documentation](https://www.federalreserve.gov/releases/g17/revhist.htm)
describes the broader archive. Coverage for each analysis depends on the
availability of its specific series and release ages in the file.

## Level and date records

The [level extract](g17_levels.txt) contains annual records for seasonally
adjusted levels (suffix `.s`) at four ages, `init`, `rev1`, `rev2` and
`rev3`. It preserves the order in the source file.

| Series | Code | Extract years | Annual records |
|---|---|---|---:|
| Total industrial production | b50001 | 1982–2024 | 172 |
| Manufacturing | b00004 | 2003–2024 | 88 |
| Mining | g21 | 2003–2024 | 88 |
| Electric and gas utilities | g2211a2 | 2003–2024 | 88 |

Each of the 436 records contains 12 monthly levels. The extra year at the
start of each extract supplies the December denominator for January growth.
A second reading of the same archive confirmed the selected values. Both
readings rely on one source.

The [506 report dates](g17_dates.csv) come from the Board's
[release calendar](https://www.federalreserve.gov/releases/g17/release_dates.htm).
The dates run from February 1983 through March 2025, covering the initial
estimate for the first training month through the third estimate for the
last target. Each report falls in the expected month, including the
October 28, 2013 publication. The decision in the replay follows the
corresponding report.

The parser checks calendar dates and the sequence of report months.
Another valid day in the same month would pass that sequence check.
The Board's calendar supplies the exact dates. The [manifest](evidence.sha256)
detects changes to the saved records. These checks establish monthly order
without resolving intraday availability or reconstructing every correction
from individual press releases.

## Growth from a single publication

The January growth rate uses January and December levels from the same
report, following section III of the Board's [documentation](https://www.federalreserve.gov/releases/g17/revhist.htm).

| Estimate of January growth | January numerator | December denominator |
|---|---|---|
| First, published in February | Initial level | First revision |
| Second, published in March | First revision | Second revision |
| Third, published in April | Second revision | Third revision |

Dividing consecutive initial estimates would mix reports and could mix
index bases. Each growth rate is 100 times the ratio minus 100. The
calculation keeps full floating-point precision, but rounding in the
archived levels can still change the result relative to the published
headline. Training inputs before 1992 have coarser precision.

The 2004–2024 histories use their own growth series. Regression training
begins in March 2004, after two lags become available. The two production
periods share a December boundary level month and no scored target months.

## Comparing the archive with the saved inputs

From the repository root, the following command checks a downloaded file
against the saved levels.

```sh
python src/study_data.py path/to/revh_sa.txt
```

The [input parser](../src/study_data.py) matches records by series, year
and release age, so row order can differ. Missing or duplicate required
records, invalid levels and changed values cause the comparison to fail.
Records outside the specified coverage are ignored. The online file can
change. Reproduction uses the saved extract.

The [payroll audit](../data/SOURCES.md) documents a separate archive.
The payroll checks apply its correction dates and compare operational
forecasts and decision records with the original study.
