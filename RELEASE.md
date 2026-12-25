# TimeLens — Model Selection Stability in Economic Forecasting

**Version 1.1.1** · 24 December 2026 · Chandra Niredi

[Research brief](docs/TimeLens.pdf) · [Offline explorer](docs/TimeLens.html) · [Reproduction guide](REPRODUCING.md)

## Primary comparison

Updating historical predictors changed three annual model choices for US industrial production in 1992–2003. With seven candidates, the refreshed procedure lowered mean absolute error by 0.00749 percentage points. With four candidates, it raised error by 0.00598 points. Both comparisons used the same 144 outcomes.

## Exploratory findings

- **Validation scores.** Of 288 individual omissions, 79 changed at least one choice. In 13 cases the procedures made the same switch, leaving their relative error unchanged. Of the 66 omissions that changed the gap, eight reversed its sign. The [joint omission test](research/overlap.md) examines all 156 distinct validation months.
- **Decision schedule.** Across the 43-year history, refreshing reduced error in 226 of 300 schedules using seven candidates. Only 16 of those 226 also beat both fixed benchmarks, Huber regression and the expanding median. The [schedules](research/stability/TABLES.md#schedule-sensitivity) share outcomes.
- **Agreement.** Both procedures selected the 12-month mean for 2009. Its error exceeded Huber’s by 0.49520 percentage points. The [annual comparisons](research/stability/TABLES.md#what-if-the-selectors-agree) show all 43 years and the effect of excluding each year from scoring.

The [evaluation plan](research/PLAN.md) specified the primary comparison. The choice of Huber as a fixed benchmark, the 2009 example and the effects of validation omissions on subsequent errors were examined retrospectively.
