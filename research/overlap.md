# One score in two January rankings

**Exploratory analysis.** Removing the January 1998 score from the January
2000 decision reverses the twelve-year MAE comparison. Removing it from
both decisions that used it leaves the original direction intact.

This check follows the [planned study](PLAN.md) of US industrial production.
Training starts in 1983. Each January from 1992 to 2003, two procedures
rank seven rules on 24 monthly forecasts. Original validation uses the
predictors available at each forecast date. Refreshed validation uses
updates available by the January decision, capped at the third estimate.
The comparison keeps the fits, training data, candidate forecasts and all
144 first-estimate targets fixed. Only the weights of past validation
errors change.

## Why the two decisions offset each other

Moving a 24-month validation window forward by one year leaves 12 months
in common. January 1998 enters both the January 1999 and January 2000
rankings. The table removes its score for every candidate under both
procedures in the indicated years. The original selector keeps the
12-month median in 1999 and the 12-month mean in 2000 in all four cases.

| Omit January 1998 from | Refreshed choice in 1999 | Refreshed choice in 2000 | 12-year MAE gap (pp) |
|---|---|---|---:|
| Neither ranking | AR(1) | AR(1) | −0.00749 |
| 1999 only | 12-month mean | AR(1) | −0.01197 |
| 2000 only | AR(1) | 12-month mean | +0.00175 |
| Both rankings | 12-month mean | 12-month mean | −0.00273 |

The gap is refreshed minus original mean absolute error (MAE) in percentage
points (pp) of monthly growth. Negative values favor refreshing. Replacing
AR(1) with the mean in 2000 removes a gain and adds 0.00924 pp to the
overall gap. Making the same replacement in 1999 turns a loss into a gain,
subtracting 0.00448 pp. Together, the changes leave a gap of −0.00273 pp.

## Why partial weights matter

Of [288 individual uses](stability/omissions.csv), eight reversed the sign
when omitted from one ranking. Of 156 distinct months, four reversed the
sign when omitted from every ranking that used them. Nine months produced
a reversal for at least one open interval of partial weight reductions.

July 1998 illustrates why these counts differ. Reducing its weight by 10%
in both rankings changes only the refreshed 2000 winner and gives a gap of
+0.00175 pp. At 25% the refreshed 1999 winner also changes and the gap
returns to −0.00273 pp. Fully omitting the score misses the reversal.

For a rule with total validation loss *S* and monthly loss *L*, reducing
that month's weight by a fraction *r* gives a weighted sum *S − rL*. The
denominator *24 − r* is common to all candidates. The
[calculation](../src/overlap.py) finds the pairwise crossings of these
sums in the affected rankings and evaluates the winners between crossings.
July's reversal spans approximately 8.43% to 21.93% reduction. The interval
analysis excludes exact ties. Full deletions use the original rule order
for ties.

The command `python src/overlap.py` reproduces these results from the
repository root. The [tests](../src/test_overlap.py) check every single
omission and reconstruct each joint omission by adding the changes from
its affected years. These overlapping comparisons describe sensitivity
within one history. Their frequencies do not estimate future probabilities.
