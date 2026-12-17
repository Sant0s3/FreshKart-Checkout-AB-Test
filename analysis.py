
import numpy as np
import pandas as pd
from scipy import stats

# ============================================================
# FRESHKART CHECKOUT A/B TEST
# COMPLETE STATISTICAL ANALYSIS
# ============================================================

ALPHA = 0.05
BONFERRONI_ALPHA = ALPHA / 3

PERMUTATIONS = 10_000
BOOTSTRAP_RESAMPLES = 10_000
RANDOM_SEED = 2026

POWER_SIMULATIONS = 2_000
POWER_SEED = 2027

PEEK_SIMULATIONS = 5_000
PEEK_SEED = 2028

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def two_proportion_pvalue(
    conversions_a,
    users_a,
    conversions_b,
    users_b
):
    if users_a == 0 or users_b == 0:
        return 1.0

    rate_a = conversions_a / users_a
    rate_b = conversions_b / users_b

    pooled = (
        conversions_a + conversions_b
    ) / (users_a + users_b)

    standard_error = np.sqrt(
        pooled * (1 - pooled) *
        (1 / users_a + 1 / users_b)
    )

    if standard_error == 0:
        return 1.0

    z_value = (rate_b - rate_a) / standard_error

    return 2 * stats.norm.sf(abs(z_value))


def calculate_conversion_ci(x_a, n_a, x_b, n_b):

    rate_a = x_a / n_a
    rate_b = x_b / n_b

    difference = rate_b - rate_a

    se = np.sqrt(
        rate_a * (1 - rate_a) / n_a +
        rate_b * (1 - rate_b) / n_b
    )

    lower = difference - 1.96 * se
    upper = difference + 1.96 * se

    return rate_a, rate_b, difference, lower, upper


# ============================================================
# 1. LOAD DATA
# ============================================================

print("=" * 70)
print("FRESHKART CHECKOUT A/B - COMPLETE STATISTICAL ANALYSIS")
print("=" * 70)

df = pd.read_csv("checkout_ab_test.csv")

print("\n1. INITIAL DATASET INFORMATION")
print("-" * 70)

print(f"Dataset shape: {df.shape}")

print("\nMissing values:")
print(df.isnull().sum())

# ============================================================
# 2. DUPLICATE INVESTIGATION
# ============================================================

print("\n2. DUPLICATE INVESTIGATION")
print("-" * 70)

print(f"Exact duplicate rows: {df.duplicated().sum()}")
print(f"Duplicate user IDs: {df.duplicated(subset='user_id').sum()}")

df = df.drop_duplicates(
    subset="user_id",
    keep="first"
).copy()

print(f"Rows after deduplication: {len(df):,}")
print(f"Unique users: {df['user_id'].nunique():,}")

# ============================================================
# 3. DATA QUALITY CHECKS
# ============================================================

print("\n3. DATA QUALITY CHECKS")
print("-" * 70)

checks = {
    "Order value on non-converters": (
        (df["converted"] == 0) &
        (df["order_value_egp"] > 0)
    ).sum(),

    "Refunds on non-converters": (
        (df["converted"] == 0) &
        (df["refunded"] == 1)
    ).sum(),

    "Negative page-load times": (
        df["page_load_seconds"] < 0
    ).sum(),

    "Invalid conversion values": (
        ~df["converted"].isin([0, 1])
    ).sum(),

    "Invalid refund values": (
        ~df["refunded"].isin([0, 1])
    ).sum(),

    "Invalid group values": (
        ~df["group"].isin(["A", "B"])
    ).sum(),

    "Invalid device values": (
        ~df["device"].isin(["mobile", "desktop"])
    ).sum(),

    "Invalid visit days": (
        ~df["visit_day"].between(1, 14)
    ).sum(),

    "Negative order values": (
        df["order_value_egp"] < 0
    ).sum()
}

for name, value in checks.items():
    print(f"{name}: {value}")

# ============================================================
# 4. SAMPLE RATIO MISMATCH
# ============================================================

print("\n4. SAMPLE RATIO MISMATCH")
print("-" * 70)

group_counts = (
    df["group"]
    .value_counts()
    .reindex(["A", "B"], fill_value=0)
)

srm_stat, srm_pvalue = stats.chisquare(
    group_counts.to_numpy(),
    f_exp=np.array([len(df) / 2, len(df) / 2])
)

print(group_counts)
print(f"SRM chi-square: {srm_stat:.6f}")
print(f"SRM p-value: {srm_pvalue:.6f}")

# ============================================================
# 5. DEVICE BALANCE
# ============================================================

print("\n5. DEVICE BALANCE")
print("-" * 70)

device_counts = pd.crosstab(
    df["group"],
    df["device"]
).reindex(
    index=["A", "B"],
    columns=["mobile", "desktop"],
    fill_value=0
)

device_proportions = device_counts.div(
    device_counts.sum(axis=1),
    axis=0
)

print("\nDevice counts:")
print(device_counts)

print("\nDevice proportions:")
print(device_proportions)

balance_stat, balance_pvalue, _, _ = (
    stats.chi2_contingency(device_counts)
)

print(f"Device balance p-value: {balance_pvalue:.6f}")

# ============================================================
# 6. DESCRIPTIVE SUMMARY
# ============================================================

print("\n6. DESCRIPTIVE SUMMARY")
print("-" * 70)

for group_name, group_data in df.groupby("group"):

    users = len(group_data)
    conversions = int(group_data["converted"].sum())

    converters = group_data[
        group_data["converted"] == 1
    ]

    print(f"\nGROUP {group_name}")
    print(f"Users: {users:,}")
    print(f"Conversions: {conversions:,}")
    print(f"Conversion rate: {conversions / users:.4%}")
    print(
        f"Mean order value: "
        f"{converters['order_value_egp'].mean():.2f} EGP"
    )
    print(
        f"Median order value: "
        f"{converters['order_value_egp'].median():.2f} EGP"
    )
    print(
        f"Mean page-load time: "
        f"{group_data['page_load_seconds'].mean():.4f} seconds"
    )

# ============================================================
# 7. PRIMARY METRIC: CONVERSION RATE
# ============================================================

print("\n7. PRIMARY METRIC - CONVERSION RATE")
print("-" * 70)

a = df[df["group"] == "A"]
b = df[df["group"] == "B"]

n_a = len(a)
n_b = len(b)

x_a = int(a["converted"].sum())
x_b = int(b["converted"].sum())

p_a = x_a / n_a
p_b = x_b / n_b

difference = p_b - p_a
relative_lift = difference / p_a

print(f"Group A: {p_a:.4%}")
print(f"Group B: {p_b:.4%}")
print(f"Absolute difference: {difference:.4%}")
print(f"Relative lift: {relative_lift:.4%}")

# Hand-built pooled two-proportion z-test

pooled_rate = (x_a + x_b) / (n_a + n_b)

pooled_se = np.sqrt(
    pooled_rate * (1 - pooled_rate) *
    (1 / n_a + 1 / n_b)
)

z_statistic = difference / pooled_se

p_value_z = 2 * stats.norm.sf(abs(z_statistic))

print("\nTwo-proportion z-test:")
print(f"Z-statistic: {z_statistic:.6f}")
print(f"P-value: {p_value_z:.6f}")

# Chi-square test

contingency_table = np.array([
    [x_a, n_a - x_a],
    [x_b, n_b - x_b]
])

chi2_stat, chi2_p, _, _ = stats.chi2_contingency(
    contingency_table,
    correction=False
)

print("\nChi-square test:")
print(f"Chi-square: {chi2_stat:.6f}")
print(f"P-value: {chi2_p:.6f}")
print(f"Z-squared: {z_statistic ** 2:.6f}")

# 95% unpooled confidence interval

unpooled_se = np.sqrt(
    p_a * (1 - p_a) / n_a +
    p_b * (1 - p_b) / n_b
)

z_critical = stats.norm.ppf(0.975)

ci_lower = difference - z_critical * unpooled_se
ci_upper = difference + z_critical * unpooled_se

print("\n95% confidence interval:")
print(f"[{ci_lower:.4%}, {ci_upper:.4%}]")

# Permutation test

print("\nPermutation test:")

permutation_rng = np.random.default_rng(RANDOM_SEED)

combined = df["converted"].to_numpy()
extreme_count = 0

for _ in range(PERMUTATIONS):

    shuffled = permutation_rng.permutation(combined)

    perm_a = shuffled[:n_a]
    perm_b = shuffled[n_a:]

    perm_difference = perm_b.mean() - perm_a.mean()

    if abs(perm_difference) >= abs(difference):
        extreme_count += 1

permutation_p = (
    (extreme_count + 1) /
    (PERMUTATIONS + 1)
)

print(f"Permutations: {PERMUTATIONS:,}")
print(f"Permutation p-value: {permutation_p:.6f}")

# ============================================================
# 8. SECONDARY METRIC: ORDER VALUE
# ============================================================

print("\n8. SECONDARY METRIC - ORDER VALUE")
print("-" * 70)

orders_a = a.loc[
    a["converted"] == 1,
    "order_value_egp"
].to_numpy()

orders_b = b.loc[
    b["converted"] == 1,
    "order_value_egp"
].to_numpy()

mean_a = orders_a.mean()
mean_b = orders_b.mean()

mean_difference = mean_b - mean_a

print(f"Group A converters: {len(orders_a):,}")
print(f"Group B converters: {len(orders_b):,}")
print(f"Group A mean order value: {mean_a:.2f} EGP")
print(f"Group B mean order value: {mean_b:.2f} EGP")
print(f"Mean difference (B - A): {mean_difference:.2f} EGP")

# Welch's t-test

welch_stat, welch_p = stats.ttest_ind(
    orders_b,
    orders_a,
    equal_var=False
)

print("\nWelch's t-test:")
print(f"T-statistic: {welch_stat:.6f}")
print(f"P-value: {welch_p:.6g}")

# Welch confidence interval

var_a = orders_a.var(ddof=1)
var_b = orders_b.var(ddof=1)

se_difference = np.sqrt(
    var_a / len(orders_a) +
    var_b / len(orders_b)
)

df_welch = (
    (var_a / len(orders_a) + var_b / len(orders_b)) ** 2
    /
    (
        (var_a / len(orders_a)) ** 2 / (len(orders_a) - 1)
        +
        (var_b / len(orders_b)) ** 2 / (len(orders_b) - 1)
    )
)

t_critical = stats.t.ppf(
    1 - ALPHA / 2,
    df_welch
)

mean_ci_lower = mean_difference - t_critical * se_difference
mean_ci_upper = mean_difference + t_critical * se_difference

print(
    f"Welch 95% CI: "
    f"[{mean_ci_lower:.2f}, {mean_ci_upper:.2f}] EGP"
)

# Bootstrap median confidence intervals

print("\nBootstrap median confidence intervals:")

bootstrap_a_rng = np.random.default_rng(RANDOM_SEED + 1)
bootstrap_b_rng = np.random.default_rng(RANDOM_SEED + 2)

boot_a = stats.bootstrap(
    (orders_a,),
    np.median,
    confidence_level=0.95,
    n_resamples=BOOTSTRAP_RESAMPLES,
    method="percentile",
    random_state=bootstrap_a_rng
)

boot_b = stats.bootstrap(
    (orders_b,),
    np.median,
    confidence_level=0.95,
    n_resamples=BOOTSTRAP_RESAMPLES,
    method="percentile",
    random_state=bootstrap_b_rng
)

print(f"Group A median: {np.median(orders_a):.2f} EGP")
print(
    f"Group A median 95% CI: "
    f"[{boot_a.confidence_interval.low:.2f}, "
    f"{boot_a.confidence_interval.high:.2f}] EGP"
)

print(f"Group B median: {np.median(orders_b):.2f} EGP")
print(
    f"Group B median 95% CI: "
    f"[{boot_b.confidence_interval.low:.2f}, "
    f"{boot_b.confidence_interval.high:.2f}] EGP"
)

# ============================================================
# 9. GUARDRAIL 1: REFUND RATE
# ============================================================

print("\n9. GUARDRAIL 1 - REFUND RATE")
print("-" * 70)

refunds_a = int(a["refunded"].sum())
refunds_b = int(b["refunded"].sum())

refund_rate_a = refunds_a / x_a
refund_rate_b = refunds_b / x_b

refund_difference = refund_rate_b - refund_rate_a

print(f"Group A refunds: {refunds_a}/{x_a}")
print(f"Group B refunds: {refunds_b}/{x_b}")
print(f"Group A refund rate: {refund_rate_a:.4%}")
print(f"Group B refund rate: {refund_rate_b:.4%}")
print(f"Difference (B - A): {refund_difference:.4%}")

refund_table = np.array([
    [refunds_a, x_a - refunds_a],
    [refunds_b, x_b - refunds_b]
])

refund_chi2, refund_p, _, _ = stats.chi2_contingency(
    refund_table,
    correction=False
)

print("\nTwo-proportion chi-square test:")
print(f"Chi-square statistic: {refund_chi2:.6f}")
print(f"P-value: {refund_p:.6f}")

# ============================================================
# 10. GUARDRAIL 2: PAGE-LOAD TIME
# ============================================================

print("\n10. GUARDRAIL 2 - PAGE-LOAD TIME")
print("-" * 70)

load_a = a["page_load_seconds"].to_numpy()
load_b = b["page_load_seconds"].to_numpy()

load_mean_a = load_a.mean()
load_mean_b = load_b.mean()

load_difference = load_mean_b - load_mean_a

print(f"Group A mean: {load_mean_a:.4f} seconds")
print(f"Group B mean: {load_mean_b:.4f} seconds")
print(f"Difference (B - A): {load_difference:.4f} seconds")

load_stat, load_p = stats.ttest_ind(
    load_b,
    load_a,
    equal_var=False
)

print("\nWelch's t-test:")
print(f"T-statistic: {load_stat:.6f}")
print(f"P-value: {load_p:.6e}")

# Welch confidence interval for page-load time

load_var_a = load_a.var(ddof=1)
load_var_b = load_b.var(ddof=1)

load_se = np.sqrt(
    load_var_a / len(load_a) +
    load_var_b / len(load_b)
)

load_df = (
    (load_var_a / len(load_a) + load_var_b / len(load_b)) ** 2
    /
    (
        (load_var_a / len(load_a)) ** 2 / (len(load_a) - 1)
        +
        (load_var_b / len(load_b)) ** 2 / (len(load_b) - 1)
    )
)

load_t_critical = stats.t.ppf(
    1 - ALPHA / 2,
    load_df
)

load_ci_lower = load_difference - load_t_critical * load_se
load_ci_upper = load_difference + load_t_critical * load_se

print(
    f"Page-load 95% CI: "
    f"[{load_ci_lower:.4f}, {load_ci_upper:.4f}] seconds"
)

# Additional descriptive latency percentiles

print("\nPage-load latency percentiles:")

for group_name, values in [
    ("A", load_a),
    ("B", load_b)
]:
    print(
        f"Group {group_name}: "
        f"Median={np.median(values):.4f}s | "
        f"P75={np.percentile(values, 75):.4f}s | "
        f"P90={np.percentile(values, 90):.4f}s | "
        f"P95={np.percentile(values, 95):.4f}s"
    )

# ============================================================
# 11. BONFERRONI CORRECTION
# ============================================================

print("\n11. BONFERRONI MULTIPLE-TEST CORRECTION")
print("-" * 70)

print(f"Original alpha: {ALPHA:.6f}")
print("Number of secondary/guardrail tests: 3")
print(f"Adjusted alpha: {BONFERRONI_ALPHA:.6f}")

secondary_tests = {
    "Order value": welch_p,
    "Refund rate": refund_p,
    "Page-load time": load_p
}

for metric, pvalue in secondary_tests.items():

    significant = pvalue < BONFERRONI_ALPHA

    print(f"\n{metric}")
    print(f"P-value: {pvalue:.6g}")
    print(f"Significant after correction: {significant}")

# ============================================================
# 12. GUARDRAIL BREACH EVALUATION
# ============================================================

print("\n12. GUARDRAIL BREACH EVALUATION")
print("-" * 70)

refund_breached = (
    refund_p < BONFERRONI_ALPHA and
    refund_rate_b > refund_rate_a
)

load_breached = (
    load_p < BONFERRONI_ALPHA and
    load_mean_b > load_mean_a
)

print(f"Refund guardrail breached: {refund_breached}")
print(f"Page-load guardrail breached: {load_breached}")

# ============================================================
# 13. STATISTICAL SUMMARY
# ============================================================

print("\n13. CURRENT STATISTICAL SUMMARY")
print("=" * 70)

print("\nPRIMARY METRIC")
print(f"Conversion difference: {difference:.4%}")
print(f"Conversion p-value: {p_value_z:.6f}")
print(f"Conversion 95% CI: [{ci_lower:.4%}, {ci_upper:.4%}]")

print("\nSECONDARY METRIC")
print(f"Mean order value difference: {mean_difference:.2f} EGP")
print(f"Order value p-value: {welch_p:.6f}")

print("\nGUARDRAILS")
print(f"Refund rate difference: {refund_difference:.4%}")
print(f"Refund p-value: {refund_p:.6f}")
print(f"Page-load difference: {load_difference:.4f} seconds")
print(f"Page-load p-value: {load_p:.6e}")

print("\nGUARDRAIL STATUS")
print(f"Refund breached: {refund_breached}")
print(f"Page-load breached: {load_breached}")

# ============================================================
# 14. STATISTICAL POWER AUDIT
# ============================================================

print("\n14. STATISTICAL POWER AUDIT")
print("=" * 70)

BASELINE_RATE = 0.10
TREATMENT_RATE = 0.11

N_A = n_a
N_B = n_b

power_rng = np.random.default_rng(POWER_SEED)

# 14.1 Power simulation

print("\n14.1 POWER SIMULATION")
print("-" * 70)

print(f"Control conversion rate: {BASELINE_RATE:.2%}")
print(f"Treatment conversion rate: {TREATMENT_RATE:.2%}")
print(f"Control sample size: {N_A:,}")
print(f"Treatment sample size: {N_B:,}")
print(f"Simulations: {POWER_SIMULATIONS:,}")

significant_results = 0

for _ in range(POWER_SIMULATIONS):

    simulated_a = power_rng.binomial(
        1,
        BASELINE_RATE,
        N_A
    )

    simulated_b = power_rng.binomial(
        1,
        TREATMENT_RATE,
        N_B
    )

    conversions_a = simulated_a.sum()
    conversions_b = simulated_b.sum()

    pvalue = two_proportion_pvalue(
        conversions_a,
        N_A,
        conversions_b,
        N_B
    )

    if pvalue < ALPHA:
        significant_results += 1

estimated_power = significant_results / POWER_SIMULATIONS

print(f"Significant simulations: {significant_results:,}")
print(f"Estimated statistical power: {estimated_power:.4%}")
print("Target statistical power: 80.00%")

# 14.2 A/A simulation

print("\n14.2 A/A FALSE POSITIVE AUDIT")
print("-" * 70)

AA_RATE = 0.10
AA_SIMULATIONS = 2_000

false_positives = 0

for _ in range(AA_SIMULATIONS):

    simulated_a = power_rng.binomial(
        1,
        AA_RATE,
        N_A
    )

    simulated_b = power_rng.binomial(
        1,
        AA_RATE,
        N_B
    )

    conversions_a = simulated_a.sum()
    conversions_b = simulated_b.sum()

    pvalue = two_proportion_pvalue(
        conversions_a,
        N_A,
        conversions_b,
        N_B
    )

    if pvalue < ALPHA:
        false_positives += 1

false_positive_rate = false_positives / AA_SIMULATIONS

print(f"A/A simulations: {AA_SIMULATIONS:,}")
print(f"False positives: {false_positives:,}")
print(f"Estimated false-positive rate: {false_positive_rate:.4%}")
print("Expected false-positive rate: approximately 5.00%")

# 14.3 Interpretation

print("\n14.3 POWER AUDIT INTERPRETATION")
print("-" * 70)

if 0.77 <= estimated_power <= 0.83:
    print("Power estimate is consistent with the 80% target.")
else:
    print("Power estimate differs from the expected 80% target.")

if 0.03 <= false_positive_rate <= 0.07:
    print("A/A false-positive rate is within the expected range.")
else:
    print("A/A false-positive rate is outside the expected range.")

print("\nPower audit completed.")

# ============================================================
# 15. PEEKING AUDIT
# ============================================================

print("\n15. PEEKING AUDIT")
print("=" * 70)

PEEK_ALPHA = 0.05

peek_rng = np.random.default_rng(PEEK_SEED)

# ------------------------------------------------------------
# 15.1 Actual experiment: cumulative daily p-values
# ------------------------------------------------------------

print("\n15.1 ACTUAL EXPERIMENT - DAILY CUMULATIVE P-VALUES")
print("-" * 70)

daily_results = []

for day in range(1, 15):

    cumulative = df[df["visit_day"] <= day]

    cumulative_a = cumulative[
        cumulative["group"] == "A"
    ]

    cumulative_b = cumulative[
        cumulative["group"] == "B"
    ]

    users_a = len(cumulative_a)
    users_b = len(cumulative_b)

    conversions_a = int(cumulative_a["converted"].sum())
    conversions_b = int(cumulative_b["converted"].sum())

    pvalue = two_proportion_pvalue(
        conversions_a,
        users_a,
        conversions_b,
        users_b
    )

    daily_results.append({
        "day": day,
        "p_value": pvalue
    })

    print(
        f"Day {day:2d} | "
        f"A users: {users_a:5,} | "
        f"B users: {users_b:5,} | "
        f"A conversions: {conversions_a:4,} | "
        f"B conversions: {conversions_b:4,} | "
        f"p-value: {pvalue:.6f}"
    )

daily_results_df = pd.DataFrame(daily_results)

significant_days = daily_results_df.loc[
    daily_results_df["p_value"] < PEEK_ALPHA,
    "day"
].tolist()

print("\nDays with p-value below 0.05:")
print(significant_days if significant_days else "No days")

print(
    "\nThese are repeated cumulative looks at the same experiment, "
    "not independent experiments."
)

# ------------------------------------------------------------
# 15.2 A/A simulation with daily peeking
# ------------------------------------------------------------

print("\n15.2 A/A SIMULATION - DAILY PEEKING")
print("-" * 70)

daily_sample_sizes = []

for day in range(1, 15):

    day_data = df[df["visit_day"] == day]

    day_a = len(day_data[day_data["group"] == "A"])
    day_b = len(day_data[day_data["group"] == "B"])

    daily_sample_sizes.append((day_a, day_b))

print(f"A/A simulations: {PEEK_SIMULATIONS:,}")
print(f"Daily significance threshold: {PEEK_ALPHA:.2f}")
print("Stopping rule: Stop at the first significant daily look.")

false_positive_experiments = 0
stopping_days = []

for simulation in range(PEEK_SIMULATIONS):

    cumulative_users_a = 0
    cumulative_users_b = 0

    cumulative_conversions_a = 0
    cumulative_conversions_b = 0

    found_significance = False

    for day_index, (day_a, day_b) in enumerate(
        daily_sample_sizes,
        start=1
    ):

        conversions_a = peek_rng.binomial(day_a, AA_RATE)
        conversions_b = peek_rng.binomial(day_b, AA_RATE)

        cumulative_users_a += day_a
        cumulative_users_b += day_b

        cumulative_conversions_a += conversions_a
        cumulative_conversions_b += conversions_b

        pvalue = two_proportion_pvalue(
            cumulative_conversions_a,
            cumulative_users_a,
            cumulative_conversions_b,
            cumulative_users_b
        )

        if pvalue < PEEK_ALPHA:

            false_positive_experiments += 1
            stopping_days.append(day_index)
            found_significance = True
            break

    if not found_significance:
        stopping_days.append(None)

# 15.3 Results

peeking_false_positive_rate = (
    false_positive_experiments / PEEK_SIMULATIONS
)

print("\n15.3 A/A DAILY PEEKING RESULTS")
print("-" * 70)

print(f"Total simulations: {PEEK_SIMULATIONS:,}")
print(f"False positives: {false_positive_experiments:,}")
print(
    f"False-positive rate: "
    f"{peeking_false_positive_rate:.4%}"
)

# 15.4 Stopping-day distribution

print("\n15.4 STOPPING-DAY DISTRIBUTION")
print("-" * 70)

for day in range(1, 15):

    count = sum(
        recorded_day == day
        for recorded_day in stopping_days
    )

    print(
        f"Day {day:2d}: {count:4,} "
        f"({count / PEEK_SIMULATIONS:.2%})"
    )

no_significance = sum(
    recorded_day is None
    for recorded_day in stopping_days
)

print(
    f"No significant result: {no_significance:,} "
    f"({no_significance / PEEK_SIMULATIONS:.2%})"
)

# 15.5 Comparison

print("\n15.5 FALSE-POSITIVE RATE COMPARISON")
print("-" * 70)

print(f"Nominal single-test alpha: {PEEK_ALPHA:.2%}")
print(
    f"Daily-peeking false-positive rate: "
    f"{peeking_false_positive_rate:.2%}"
)

print(
    f"Absolute inflation: "
    f"{peeking_false_positive_rate - PEEK_ALPHA:.2%}"
)

print("\nPeeking audit completed.")

# ============================================================
# 16. EXPLORATORY DEVICE SEGMENT ANALYSIS
# ============================================================

print("\n16. EXPLORATORY DEVICE SEGMENT ANALYSIS")
print("=" * 70)

segment_results = []

for device_name in ["mobile", "desktop"]:

    segment = df[df["device"] == device_name]

    group_a = segment[segment["group"] == "A"]
    group_b = segment[segment["group"] == "B"]

    segment_n_a = len(group_a)
    segment_n_b = len(group_b)

    segment_x_a = int(group_a["converted"].sum())
    segment_x_b = int(group_b["converted"].sum())

    rate_a, rate_b, segment_difference, lower, upper = (
        calculate_conversion_ci(
            segment_x_a,
            segment_n_a,
            segment_x_b,
            segment_n_b
        )
    )

    print(f"\nEXPLORATORY SEGMENT: {device_name.upper()}")
    print("-" * 70)

    print(f"Group A users: {segment_n_a:,}")
    print(f"Group A conversions: {segment_x_a:,}")
    print(f"Group A conversion rate: {rate_a:.4%}")

    print(f"\nGroup B users: {segment_n_b:,}")
    print(f"Group B conversions: {segment_x_b:,}")
    print(f"Group B conversion rate: {rate_b:.4%}")

    print(f"\nConversion difference (B - A): {segment_difference:.4%}")
    print(f"95% confidence interval: [{lower:.4%}, {upper:.4%}]")

    segment_results.append({
        "device": device_name,
        "n_a": segment_n_a,
        "n_b": segment_n_b,
        "conversions_a": segment_x_a,
        "conversions_b": segment_x_b,
        "rate_a": rate_a,
        "rate_b": rate_b,
        "difference": segment_difference,
        "ci_lower": lower,
        "ci_upper": upper
    })

print("\n" + "=" * 70)
print("SEGMENT ANALYSIS INTERPRETATION")
print("=" * 70)

print(
    "These device-level results are EXPLORATORY. "
    "They were not the primary hypothesis test."
)

print(
    "They must not override the overall experiment decision "
    "or establish a device-specific treatment effect."
)

print("\nDevice segment analysis completed.")

# ============================================================
# 17. FINAL PRE-PLANNED DECISION
# ============================================================

print("\n17. FINAL PRE-PLANNED DECISION")
print("=" * 70)

primary_pass = (
    p_value_z < ALPHA and
    ci_lower > 0
)

primary_negative = (
    p_value_z < ALPHA and
    ci_upper < 0
)

any_guardrail_breached = refund_breached or load_breached

print(f"Primary significantly positive: {primary_pass}")
print(f"Primary significantly negative: {primary_negative}")
print(f"Refund guardrail breached: {refund_breached}")
print(f"Page-load guardrail breached: {load_breached}")

if primary_negative or any_guardrail_breached:
    final_decision = "DO NOT LAUNCH"

elif primary_pass:
    final_decision = "LAUNCH"

else:
    final_decision = "EXTEND"

print("\nFINAL DECISION:", final_decision)

if final_decision == "DO NOT LAUNCH":
    print(
        "The pre-planned rejection condition was met. "
        "Do not launch the current treatment."
    )
elif final_decision == "LAUNCH":
    print(
        "The primary metric passed and neither guardrail "
        "was significantly worse."
    )
else:
    print(
        "The available evidence is insufficient. "
        "Follow the pre-planned extension rule."
    )

print("\n" + "=" * 70)
print("FRESHKART ANALYSIS COMPLETED")
print("=" * 70)
