# FreshKart Checkout A/B Test — Experiment Report

**Project:** Independent Project 4 — E-commerce Checkout A/B Test Analysis and Recommendation  
**Course:** AI-Powered Data Science & Machine Learning — Course 2  
**Experiment:** Simulated 14-day checkout A/B test  
**Final decision:** **DO NOT LAUNCH**

## 1. Executive Summary

This experiment compared FreshKart's existing three-step checkout (Group A) with a new one-page checkout (Group B). The simulated dataset contained 30,000 unique users.

The treatment increased purchase conversion from 9.9305% to 10.8467%, an absolute improvement of 0.9163 percentage points and a relative lift of 9.2270%. The primary result was statistically significant (p = 0.009306; 95% CI: 0.2259 to 1.6067 percentage points).

However, average page-load time increased by 0.1096 seconds. This deterioration was statistically significant even after the pre-planned Bonferroni correction (p = 1.577054 × 10⁻¹⁴; 95% CI: 0.0817 to 0.1376 seconds).

The pre-written decision rule rejects a treatment if either guardrail is significantly worse. Therefore, the final recommendation is **DO NOT LAUNCH** the current treatment.

## 2. Business Question and Experiment Design

### Business question

Does replacing the three-step checkout with a one-page checkout improve purchase conversion without significantly worsening refund rate or page-load performance?

### Experiment groups

- **A — Control:** Three-step checkout.
- **B — Treatment:** One-page checkout.

### Planned design

| Parameter | Specification |
|---|---:|
| Planned duration | 14 days |
| Total unique users | 30,000 |
| Allocation | Approximately 50/50 |
| Baseline conversion | 10% |
| Minimum detectable effect | 1 percentage point |
| Target treatment conversion | 11% |
| Significance level | 0.05 |
| Target power | 80% |
| Planned sample size | Approximately 14,751 per group |

### Metrics

- **Primary:** Purchase conversion rate.
- **Secondary:** Average order value among converters.
- **Guardrails:** Refund rate among converters and page-load time.

The secondary metric and two guardrails were evaluated using a Bonferroni-adjusted threshold:

\[
\alpha_{\text{adjusted}} = 0.05/3 = 0.016667
\]

The experiment followed a fixed 14-day horizon. The final primary decision uses the Day 14 result, not an earlier daily p-value.

## 3. Data and Quality Decisions

### Dataset

The generated CSV initially contained 30,150 rows and eight columns. It included 150 exact duplicate rows and duplicate user IDs. Duplicates were removed by retaining the first record for each user ID, leaving **30,000 unique users**.

### Data quality checks

All of the following checks returned zero invalid records:

- Missing values.
- Order values recorded for non-converters.
- Refunds recorded for non-converters.
- Negative page-load times.
- Invalid conversion or refund values.
- Invalid group or device values.
- Invalid visit days.
- Negative order values.

### Sample ratio mismatch

| Group | Users |
|---|---:|
| A | 14,954 |
| B | 15,046 |

The sample ratio mismatch chi-square test produced χ² = 0.282133 and p = 0.595306. There was no statistically significant evidence of sample ratio mismatch.

### Device balance

| Device | Group A | Group B |
|---|---:|---:|
| Mobile | 9,676 | 9,680 |
| Desktop | 5,278 | 5,366 |

The device balance test produced p = 0.511858. There was no statistically significant evidence of device imbalance.

## 4. Results

### 4.1 Primary metric — Purchase conversion

| Metric | Group A | Group B |
|---|---:|---:|
| Users | 14,954 | 15,046 |
| Conversions | 1,485 | 1,632 |
| Conversion rate | 9.9305% | 10.8467% |

- Absolute difference (B − A): **+0.9163 percentage points**.
- Relative lift: **+9.2270%**.
- Pooled two-proportion z-statistic: 2.600593.
- Two-sided p-value: 0.009306.
- 95% unpooled confidence interval for the difference: **[0.2259, 1.6067] percentage points**.
- Chi-square statistic: 6.763082, p = 0.009306.
- Permutation test: 10,000 permutations, p = 0.010399.

The confidence interval is entirely above zero, and the p-value is below 0.05. The treatment therefore produced a statistically significant positive conversion result.

### 4.2 Secondary metric — Average order value

Order value was evaluated among converters.

| Metric | Group A | Group B |
|---|---:|---:|
| Converters | 1,485 | 1,632 |
| Mean order value | 424.01 EGP | 409.99 EGP |
| Median order value | 372.45 EGP | 358.05 EGP |

The mean difference (B − A) was **−14.01 EGP**.

Welch's t-test:
- t-statistic: −1.736146.
- p-value: 0.082638.
- 95% confidence interval for the mean difference: [−29.84, 1.81] EGP.

Bootstrap 95% confidence intervals for the group medians:
- Group A: 372.45 EGP [360.77, 386.39].
- Group B: 358.05 EGP [346.51, 371.75].

The mean difference was not statistically significant at either 0.05 or the adjusted 0.016667 threshold. This is a failure to reject the null hypothesis, not proof that order values are equal. The separate bootstrap intervals describe each group's median; they are not a formal interval for the difference between medians.

### 4.3 Guardrail — Refund rate

Refund rates were calculated among converters.

| Metric | Group A | Group B |
|---|---:|---:|
| Refunds | 86 | 96 |
| Converters | 1,485 | 1,632 |
| Refund rate | 5.7912% | 5.8824% |

The difference (B − A) was +0.0911 percentage points.

The chi-square test produced χ² = 0.011738 and p = 0.913723. The refund guardrail was not significantly worse for Group B at the adjusted threshold.

### 4.4 Guardrail — Page-load time

| Metric | Group A | Group B |
|---|---:|---:|
| Mean page-load time | 2.4051 sec | 2.5147 sec |
| Median | 2.22 sec | 2.32 sec |
| P90 | 4.00 sec | 4.21 sec |
| P95 | 4.68 sec | 4.88 sec |

The mean difference (B − A) was **+0.1096 seconds**.

Welch's t-test:
- t-statistic: 7.684970.
- p-value: 1.577054 × 10⁻¹⁴.
- 95% confidence interval: [0.0817, 0.1376] seconds.

The treatment significantly increased average page-load time. Its p-value is below the Bonferroni-adjusted threshold of 0.016667. **The page-load guardrail was breached.**

### 4.5 Multiple-testing summary

| Metric | P-value | Significant at adjusted α = 0.016667? |
|---|---:|---|
| Average order value | 0.082638 | No |
| Refund rate | 0.913723 | No |
| Page-load time | 1.577054 × 10⁻¹⁴ | Yes |

## 5. Power and Peeking Audit

### 5.1 Power simulation

The power audit simulated 2,000 experiments under conversion rates of 10% for control and 11% for treatment, using the observed group sample sizes.

- Significant simulations: 1,597 of 2,000.
- Estimated power: **79.85%**.
- Planned target: 80%.

The estimated power was consistent with the target.

### 5.2 A/A false-positive audit

Under equal 10% conversion rates in both groups:

- Simulations: 2,000.
- False positives: 105.
- Estimated false-positive rate: **5.25%**.

This is close to the nominal 5% significance level.

### 5.3 Daily peeking in the actual experiment

The cumulative daily p-values below 0.05 occurred on Days **3, 5, 7, 9, 10, 11, 12, 13, and 14**.

These repeated tests use overlapping data. They are diagnostic only. The planned fixed-horizon Day 14 p-value (0.009306) is used for the primary decision. The experiment should not be stopped early merely because an interim daily p-value becomes significant.

### 5.4 A/A sequential peeking simulation

A simulation of 5,000 A/A experiments evaluated up to 14 cumulative daily looks, stopping each simulated experiment at its first p-value below 0.05.

- Experiments with at least one significant result: 1,091 of 5,000.
- Estimated false-positive rate: **21.82%**.
- Nominal single-look alpha: 5%.
- Inflation: **16.82 percentage points**.

First significant stopping-day counts:

| Day | Experiments |
|---|---:|
| 1 | 256 |
| 2 | 149 |
| 3 | 124 |
| 4 | 100 |
| 5 | 90 |
| 6 | 57 |
| 7 | 61 |
| 8 | 57 |
| 9 | 33 |
| 10 | 31 |
| 11 | 30 |
| 12 | 32 |
| 13 | 36 |
| 14 | 35 |
| No significant result | 3,909 |

This simulation demonstrates how repeatedly checking significance and stopping at the first significant result can inflate false-positive risk.

## 6. Exploratory Device Segments

These segment analyses are **EXPLORATORY** and were not part of the pre-planned launch decision.

### Mobile

| Metric | Group A | Group B |
|---|---:|---:|
| Users | 9,676 | 9,680 |
| Conversions | 844 | 969 |
| Conversion rate | 8.7226% | 10.0103% |

Difference: +1.2877 percentage points.  
95% CI: [0.4670, 2.1085] percentage points.

**EXPLORATORY:** Mobile users showed a positive observed conversion difference in favor of the treatment.

### Desktop

| Metric | Group A | Group B |
|---|---:|---:|
| Users | 5,278 | 5,366 |
| Conversions | 641 | 663 |
| Conversion rate | 12.1448% | 12.3556% |

Difference: +0.2108 percentage points.  
95% CI: [−1.0349, 1.4566] percentage points.

**EXPLORATORY:** Desktop users showed a smaller observed positive difference, with a confidence interval that includes zero.

These results do not prove that the treatment effect differs by device. A formal treatment-by-device interaction test would be needed. Segment results do not override the overall decision.

## 7. AI Verification

An independent AI review was performed using aggregated experiment results rather than raw user-level records. Its key claims were checked against the analysis outputs.

| Claim | Verification | Verdict |
|---|---|---|
| Conversion improved by 0.9163 percentage points | Matches recomputed rates | Accepted |
| Relative lift was 9.2270% | Matches calculation | Accepted |
| Primary p-value was 0.009306 | Matches z-test and chi-square | Accepted |
| Primary 95% CI was [0.2259, 1.6067] pp | Matches calculated interval | Accepted |
| Mean order-value difference was −14.01 EGP | Matches Welch analysis | Accepted |
| Order-value result was not significant | p = 0.082638 | Accepted |
| Refund result was not significant | p = 0.913723 | Accepted |
| Page-load guardrail was breached | p = 1.577054 × 10⁻¹⁴ | Accepted |
| Power was approximately 80% | 79.85% in 2,000 simulations | Accepted |
| A/A false-positive rate was approximately 5% | 5.25% in 2,000 simulations | Accepted |
| Peeking inflated false-positive risk | Final 5,000-run estimate: 21.82% | Accepted with updated estimate |
| Device results were exploratory | Matches analysis design | Accepted |
| Final recommendation was Do Not Launch | Required by breached guardrail | Accepted |

The independent AI response initially cited a 22.9% peeking estimate from an earlier 1,000-run simulation. The final project analysis increased this to 5,000 simulations and produced the updated estimate of 21.82%; the final report uses the latter.

Any supplementary revenue-per-randomized-user calculation should be treated as descriptive unless separately tested. The complete AI response and detailed claim-by-claim review belong in `ai_verification_log.md`.

## 8. Business Recommendation

### Final decision: DO NOT LAUNCH

The primary conversion metric improved significantly, but the page-load guardrail was significantly worse after the planned multiple-testing correction. The pre-written decision rule therefore rejects launch.

For business translation, the estimated conversion lift of 0.009163 corresponds to approximately **916 additional conversions per 100,000 comparable visitors**. Applying the primary confidence interval gives an approximate range of **226 to 1,607 additional conversions per 100,000 visitors**. These are extrapolations from the simulated estimate, not guaranteed outcomes.

Recommended next steps:

1. Profile the one-page checkout to identify the cause of slower loading.
2. Optimize rendering, network requests, and unnecessary resources.
3. Re-measure performance, including P90 and P95 and relevant device/network conditions.
4. Run a new controlled experiment after optimization.
5. Pre-register the hypotheses, sample size, duration, metrics, and decision rule before collecting new results.
6. Consider user-level revenue per randomized visitor in the next analysis.

## 9. Limitations

- The dataset is simulated and does not represent real FreshKart customers.
- Results demonstrate a statistical workflow, not a real production business outcome.
- Order value and refund rate were analyzed among converters. Conditioning on a post-treatment outcome can introduce selection effects because the composition of converters may differ between groups.
- Mean page-load time does not fully describe user experience; percentile and device-level monitoring are also important.
- Device segments are exploratory and no treatment-by-device interaction test was performed.
- Power and peeking simulations are Monte Carlo estimates and have simulation uncertainty.
- The experiment does not measure long-term retention, repeat purchases, or customer lifetime value.

## 10. Conclusion

The one-page checkout increased conversion by 0.9163 percentage points, a statistically significant improvement. However, it also increased average page-load time by 0.1096 seconds, significantly breaching the pre-planned guardrail.

The treatment does not satisfy the pre-written launch criteria.

**Final decision: DO NOT LAUNCH.** Optimize performance and run a new controlled experiment.

## 11. How to Reproduce

Install dependencies:

```bash
pip install numpy pandas scipy matplotlib seaborn
```

Run from the project directory:

```bash
python generate_data.py
python analysis.py
python create_figures.py
```

### Project structure

```text
ip4_checkout_ab/
├── README.md
├── AB_PLAN.md
├── generate_data.py
├── checkout_ab_test.csv
├── analysis.py
├── create_figures.py
├── EXPERIMENT_REPORT.md
├── ai_verification_log.md
└── figures/
    ├── conversion_rates.png
    ├── daily_pvalues.png
    ├── order_value_distribution.png
    ├── page_load_times.png
    └── refund_rates.png
```

All simulation scripts use fixed random seeds for reproducibility. The dataset is generated locally by `generate_data.py` and is synthetic training data only.
