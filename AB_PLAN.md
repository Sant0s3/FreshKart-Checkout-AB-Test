# FreshKart Checkout A/B Verdict
## Experiment Design Plan

**Project:** FreshKart Checkout A/B Verdict  
**Course:** AI-Powered Data Science & Machine Learning — Course 2  
**Experiment:** Three-Step Checkout vs One-Page Checkout  
**Experiment duration:** 14 days  
**Dataset:** Simulated experiment data

---

## 1. Business Question

FreshKart is evaluating whether replacing its existing three-step checkout process with a new one-page checkout improves purchase conversion.

The experiment compares:

- **Group A — Control:** Existing three-step checkout.
- **Group B — Treatment:** New one-page checkout.

The objective is to determine whether the new checkout produces a statistically and practically meaningful improvement in purchase conversion without negatively affecting order value, refund rate, or page-load time.

The final analysis will support a decision to launch, do not launch, or extend the experiment.

## 2. Decision to Support

The experiment will support one of three business decisions:

1. **Launch:** Introduce the one-page checkout.
2. **Do not launch:** Retain the existing three-step checkout.
3. **Extend:** Collect additional evidence before making a decision.

The decision will be based on the pre-planned statistical criteria rather than selecting whichever metric produces the most favorable result.

## 3. Hypotheses

### Primary metric: Purchase Conversion Rate

Let:

- \(p_A\) = conversion rate of the three-step checkout.
- \(p_B\) = conversion rate of the one-page checkout.

**Null hypothesis (H0):**

\[
p_A = p_B
\]

There is no difference in purchase conversion rates between the two checkout experiences.

**Alternative hypothesis (H1):**

\[
p_A \neq p_B
\]

There is a difference in purchase conversion rates between the two checkout experiences.

The hypothesis test is two-sided.

## 4. Metrics

| Metric | Classification | Definition |
|---|---|---|
| Purchase conversion rate | Primary | Converted users / total users |
| Average order value | Secondary | Mean order value among converted users |
| Refund rate | Guardrail 1 | Refunded orders / converted users |
| Page-load time | Guardrail 2 | Average page-load time in seconds |

### Metric priorities

The primary metric determines whether the new checkout improves conversion.

The secondary metric provides additional context about the value of converted orders.

The guardrails identify potential negative consequences of the new checkout experience.

## 5. Experiment Design

| Parameter | Planned value |
|---|---|
| Randomization unit | Individual user |
| Control group | A — Three-step checkout |
| Treatment group | B — One-page checkout |
| Allocation | 50% / 50% |
| Experiment duration | 14 days |
| Planned total traffic | 30,000 users |
| Significance level (alpha) | 0.05 |
| Statistical power | 0.80 |
| Baseline conversion rate | 0.10 |
| Minimum detectable effect | 0.01 absolute |
| Expected treatment conversion | 0.11 |
| Hypothesis direction | Two-sided |

Each user is assigned to one checkout experience. Users are treated as independent observations.

## 6. Sample Size Calculation

The sample size is calculated using a two-proportion sample-size approximation.

The calculation uses:

- Control conversion rate: 0.10.
- Expected treatment conversion rate: 0.11.
- Significance level: 0.05.
- Statistical power: 0.80.
- Two-sided hypothesis test.

The pooled average proportion is:

\[
\bar p = \frac{p_A+p_B}{2}
\]

The sample-size formula is:

\[
n =
\frac{
\left[
Z_{1-\alpha/2}
\sqrt{2\bar p(1-\bar p)}
+
Z_{1-\beta}
\sqrt{p_A(1-p_A)+p_B(1-p_B)}
\right]^2
}{
(p_B-p_A)^2
}
\]

The following Python function implements this calculation.

```python
import numpy as np
from scipy.stats import norm


def calculate_sample_size(
    p_control=0.10,
    p_treatment=0.11,
    alpha=0.05,
    power=0.80
):
    """Calculate the required sample size per group."""

    pooled_proportion = (p_control + p_treatment) / 2

    z_alpha = norm.ppf(1 - alpha / 2)
    z_beta = norm.ppf(power)

    numerator = (
        z_alpha * np.sqrt(
            2 * pooled_proportion * (1 - pooled_proportion)
        )
        + z_beta * np.sqrt(
            p_control * (1 - p_control)
            + p_treatment * (1 - p_treatment)
        )
    ) ** 2

    denominator = (p_treatment - p_control) ** 2

    return int(np.ceil(numerator / denominator))


required_per_group = calculate_sample_size()

total_required = required_per_group * 2

print(f"Required users per group: {required_per_group:,}")
print(f"Total required users: {total_required:,}")
```

**Expected result:** approximately 14,751 users per group, or 29,502 users in total.

The calculation will be verified during implementation.

## 7. Experiment Duration

The dataset specification provides approximately 30,000 users over 14 days.

Average daily traffic:

\[
\text{Daily traffic}=\frac{30,000}{14}
\]

The estimated duration is:

\[
\text{Duration days}=
\frac{\text{Total required users}}{\text{Average daily traffic}}
\]

The duration will be rounded up to whole weeks.

```python
daily_visitors = 30000 / 14

duration_days = total_required / daily_visitors

duration_weeks = int(np.ceil(duration_days / 7))

print(f"Average daily visitors: {daily_visitors:.2f}")
print(f"Estimated duration: {duration_days:.2f} days")
print(f"Duration rounded up: {duration_weeks} weeks")
```

Expected result:

- Average daily traffic: approximately 2,142.86 users.
- Estimated duration: approximately 13.77 days.
- Duration rounded up: 2 weeks.

The experiment's actual dataset will contain 30,000 unique users over 14 days.

## 8. Statistical Analysis Plan

### 8.1 Primary Metric

Purchase conversion rate will be evaluated using three independent methods.

**Method 1: Hand-built pooled two-proportion Z-test**

Calculate:

- Pooled conversion proportion.
- Pooled standard error.
- Z-statistic.
- Two-sided p-value.

**Method 2: Chi-square test**

Apply a chi-square test of independence to the 2×2 conversion contingency table, with continuity correction disabled.

The chi-square statistic should equal the squared Z-statistic from the pooled two-proportion test, subject to numerical precision.

**Method 3: Permutation test**

- Pool the conversion outcomes.
- Shuffle group labels or equivalently permute the pooled outcomes.
- Preserve the original group sizes.
- Calculate the difference in conversion rates.
- Repeat at least 10,000 times.
- Estimate the two-sided permutation p-value.

All three methods will be compared at alpha = 0.05.

### 8.2 Effect Size and Confidence Intervals

The primary metric will include:

**Absolute difference:**

\[
\Delta=p_B-p_A
\]

**Relative lift:**

\[
\text{Relative lift}=\frac{p_B-p_A}{p_A}
\]

Both estimates will be reported with 95% confidence intervals.

The absolute difference will use the unpooled standard error.

The confidence intervals will be interpreted according to whether they include zero.

### 8.3 Secondary Metric: Average Order Value

Average order value will be calculated among converted users only.

The analysis will use:

- Welch's independent two-sample t-test.
- `equal_var=False`.
- Median order value for each group.
- 95% percentile bootstrap confidence interval for each group's median using `scipy.stats.bootstrap`.

### 8.4 Guardrail 1: Refund Rate

Refund rate will be calculated among converted users.

A two-proportion test will compare refund rates between groups A and B.

A significantly higher refund rate in group B will indicate a potential guardrail breach.

### 8.5 Guardrail 2: Page-Load Time

Page-load time will be compared between groups using Welch's independent two-sample t-test.

The mean difference will be reported, with positive differences interpreted according to the direction of comparison.

### 8.6 Multiple Testing Correction

The secondary metric and two guardrails form one family of three tests.

The Bonferroni-adjusted significance level is:

\[
\alpha_{\text{adjusted}}=\frac{0.05}{3}=0.01667
\]

Each result will be evaluated against this adjusted alpha.

A guardrail will be classified as breached only when group B is significantly worse at the adjusted significance level.

## 9. Data Quality and Experiment Trust Checks

Before conducting statistical tests, the dataset will be checked for:

- Dataset shape and data types.
- Missing values.
- Exact duplicated rows.
- Duplicate user IDs.
- Impossible order values on non-converted users.
- Refunds on non-converted users.
- Negative page-load times.

The 150 duplicated rows introduced by the generator will be investigated and removed by retaining one record per user.

The expected cleaned dataset will contain 30,000 unique users.

### Sample Ratio Mismatch

A chi-square goodness-of-fit test will compare the observed group counts against the expected 50/50 allocation.

A very small p-value will indicate a possible sample ratio mismatch requiring investigation before trusting the experiment results.

### Group Balance

Device distributions will be compared between groups using:

- Normalized crosstabulation.
- Chi-square test of independence.

The device balance result will be interpreted in a written sentence.

## 10. Power and False Positive Audit

At least 2,000 simulated experiments will be conducted at the planned sample size.

### Power Simulation

The simulation will assume:

- Group A conversion: 10%.
- Group B conversion: 11%.

Power will be estimated as the proportion of simulated experiments with p-values below 0.05.

The target is approximately 0.80.

### A/A Simulation

A second simulation will assume equal conversion rates:

- Group A conversion: 10%.
- Group B conversion: 10%.

The false positive rate will be estimated from at least 2,000 experiments.

The target is approximately 0.05.

Both estimates will be compared with their planned targets.

## 11. Peeking Audit

The analysis will calculate cumulative chi-square p-values after each day from day 1 through day 14.

The analysis will:

- Calculate the cumulative conversion result for every day.
- Plot daily cumulative p-values.
- Add a horizontal reference line at 0.05.
- List all days where p-values fall below 0.05.
- Simulate at least 500 A/A experiments with 14 daily looks.

The simulation will estimate how often repeatedly checking the data produces a false positive.

The final business decision will use the day-14 result only.

## 12. Exploratory Device Segments

Conversion rates will be explored separately for:

- Mobile users.
- Desktop users.

For each device segment, the analysis will report:

- Number of users in each group.
- Conversion rate in each group.
- Absolute conversion-rate difference.
- 95% confidence interval.

Every segment finding will be labelled **EXPLORATORY**.

Segment findings will not influence the launch decision because they were not part of the original experiment plan.

## 13. AI Verification

An AI assistant will receive aggregated experiment statistics only.

No raw user-level records or personally identifiable information will be shared.

The AI will be asked to interpret the experiment and provide a statistical conclusion.

Its response will be recorded verbatim in `ai_verification_log.md`.

Every statistical claim will be independently checked using:

1. Input verification.
2. Independent statistical recomputation.
3. Simulation verification where applicable.
4. Effect-size and confidence-interval verification.
5. Wording and interpretation verification.

Each claim will receive one verdict:

- Accepted.
- Corrected.
- Rejected.

The final conclusion will reflect the independently verified results.

## 14. Fixed-Sample Decision Rule

The final decision will be made using the day-14 results only.

The primary significance threshold is 0.05.

The secondary metric and guardrails use the Bonferroni-adjusted threshold of 0.01667.

### Launch

Recommend **Launch** when:

- The primary two-sided p-value is below 0.05.
- The 95% confidence interval for the absolute conversion difference is entirely above zero.
- Neither guardrail is significantly worse for group B at the adjusted alpha of 0.01667.

The secondary metric will be reported as additional business context.

### Do not launch

Recommend **Do not launch** when either condition holds:

- The primary p-value is below 0.05 and the 95% confidence interval for the absolute conversion difference is entirely below zero.
- A guardrail is significantly worse for group B at the adjusted alpha of 0.01667.

### Extend the test

Recommend **Extend** when:

- The primary result is not statistically significant and its confidence interval includes zero.
- The evidence is insufficient to satisfy either the Launch or Do not launch criteria.

A non-significant result will be described as failure to reject the null hypothesis, not proof that there is no difference.

## 15. Business Translation

The estimated conversion improvement will be translated into additional orders per 100,000 visitors.

The calculation will use:

- The absolute conversion-rate difference.
- The lower confidence interval bound.
- The upper confidence interval bound.

The report will also explain how the average order value affects the revenue interpretation.

This translation is an estimate based on simulated data, not a guaranteed business outcome.

## 16. Changes After Seeing Data

**None.**

This experiment design and decision rule are established before generating and analysing the experiment dataset.

Any necessary changes after results are observed will be documented here with:

- The change.
- The reason.
- Whether the change affects the original analysis plan.

## 17. Limitations

- The dataset is simulated and does not represent a real company or production experiment.
- Findings apply only to the generated experiment.
- The analysis assumes independent user-level observations.
- The experiment covers only 14 days.
- Repeat purchasing, retention, and long-term customer behaviour cannot be evaluated.
- Device segments are exploratory.
- Revenue per visitor is not directly tested as the primary metric.
- Sequential testing and Bayesian A/B analysis are outside the project scope.
- The power calculation assumes a true conversion difference of 1 percentage point.

---

**Plan status:** Established before data generation and statistical analysis.

**Primary decision metric:** Purchase conversion rate.

**Primary alpha:** 0.05.

**Secondary and guardrail alpha:** 0.01667.

**Planned allocation:** 50% control / 50% treatment.