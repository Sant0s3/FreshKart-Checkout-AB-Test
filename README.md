# FreshKart Checkout A/B Test

An independent statistical analysis of a simulated A/B test comparing FreshKart's existing three-step checkout with a new one-page checkout.

## Project Objective

Evaluate whether the one-page checkout improves purchase conversion without significantly worsening refund rate or page-load performance.

## Experiment

- **Group A:** Three-step checkout (control).
- **Group B:** One-page checkout (treatment).
- **Duration:** 14 days.
- **Unique users:** 30,000.
- **Primary metric:** Purchase conversion rate.
- **Secondary metric:** Average order value.
- **Guardrails:** Refund rate and page-load time.

## Final Result

**Decision: DO NOT LAUNCH**

The one-page checkout significantly improved conversion by 0.9163 percentage points, but also significantly increased average page-load time by 0.1096 seconds.

The pre-planned decision rule requires rejecting the treatment when a guardrail is significantly worse.

## Repository Contents

- `AB_PLAN.md` — hypotheses, metrics, sample-size calculation, and decision rules.
- `generate_data.py` — reproducible simulated dataset generator.
- `checkout_ab_test.csv` — generated experiment dataset.
- `analysis.py` — data validation, statistical tests, simulations, and segment analysis.
- `create_figures.py` — visualization generation.
- `EXPERIMENT_REPORT.md` — complete statistical report and business recommendation.
- `ai_verification_log.md` — independent AI review and claim verification.
- `figures/` — generated analysis charts.

## How to Run

Install dependencies:

```bash
pip install numpy pandas scipy matplotlib seaborn
```

Generate the dataset:

```bash
python generate_data.py
```

Run the analysis:

```bash
python analysis.py
```

Generate figures:

```bash
python create_figures.py
```

## Important Note

FreshKart is a fictional training scenario. The dataset is simulated and does not represent real customer or business data.