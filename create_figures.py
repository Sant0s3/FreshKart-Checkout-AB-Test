
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

# ============================================================
# FRESHKART - FIGURE GENERATION
# ============================================================

os.makedirs("figures", exist_ok=True)

df = pd.read_csv("checkout_ab_test.csv")
df = df.drop_duplicates(subset="user_id", keep="first")

a = df[df["group"] == "A"]
b = df[df["group"] == "B"]

# ------------------------------------------------------------
# 1. CONVERSION RATE COMPARISON
# ------------------------------------------------------------

rates = [
    a["converted"].mean(),
    b["converted"].mean()
]

plt.figure(figsize=(8, 5))
plt.bar(["A - Three-step", "B - One-page"], rates)

plt.ylabel("Conversion rate")
plt.title("Checkout Conversion Rate Comparison")
plt.ylim(0, max(rates) * 1.25)
plt.gca().yaxis.set_major_formatter(
    plt.FuncFormatter(lambda y, _: f"{y:.1%}")
)

for i, value in enumerate(rates):
    plt.text(i, value, f"{value:.2%}", ha="center", va="bottom")

plt.tight_layout()
plt.savefig("figures/conversion_rates.png", dpi=150)
plt.close()


# ------------------------------------------------------------
# 2. ORDER VALUE DISTRIBUTION
# ------------------------------------------------------------

orders_a = a.loc[a["converted"] == 1, "order_value_egp"]
orders_b = b.loc[b["converted"] == 1, "order_value_egp"]

plt.figure(figsize=(8, 5))
plt.boxplot(
    [orders_a, orders_b],
    tick_labels=["A - Three-step", "B - One-page"],
    showfliers=False
)

plt.ylabel("Order value (EGP)")
plt.title("Order Value Distribution Among Converters")
plt.tight_layout()
plt.savefig("figures/order_value_distribution.png", dpi=150)
plt.close()


# ------------------------------------------------------------
# 3. REFUND RATE COMPARISON
# ------------------------------------------------------------

refund_rates = [
    a.loc[a["converted"] == 1, "refunded"].mean(),
    b.loc[b["converted"] == 1, "refunded"].mean()
]

plt.figure(figsize=(8, 5))
plt.bar(["A - Three-step", "B - One-page"], refund_rates)

plt.ylabel("Refund rate")
plt.title("Refund Rate Among Converters")
plt.ylim(0, max(refund_rates) * 1.3)
plt.gca().yaxis.set_major_formatter(
    plt.FuncFormatter(lambda y, _: f"{y:.1%}")
)

for i, value in enumerate(refund_rates):
    plt.text(i, value, f"{value:.2%}", ha="center", va="bottom")

plt.tight_layout()
plt.savefig("figures/refund_rates.png", dpi=150)
plt.close()


# ------------------------------------------------------------
# 4. PAGE-LOAD TIME COMPARISON
# ------------------------------------------------------------

load_means = [
    a["page_load_seconds"].mean(),
    b["page_load_seconds"].mean()
]

plt.figure(figsize=(8, 5))
plt.bar(["A - Three-step", "B - One-page"], load_means)

plt.ylabel("Mean page-load time (seconds)")
plt.title("Page-Load Time Comparison")
plt.ylim(0, max(load_means) * 1.2)

for i, value in enumerate(load_means):
    plt.text(i, value, f"{value:.3f}s", ha="center", va="bottom")

plt.tight_layout()
plt.savefig("figures/page_load_times.png", dpi=150)
plt.close()


# ------------------------------------------------------------
# 5. DAILY CUMULATIVE P-VALUES
# ------------------------------------------------------------

daily_pvalues = []

for day in range(1, 15):

    cumulative = df[df["visit_day"] <= day]

    group_a = cumulative[cumulative["group"] == "A"]
    group_b = cumulative[cumulative["group"] == "B"]

    x_a = group_a["converted"].sum()
    x_b = group_b["converted"].sum()

    n_a = len(group_a)
    n_b = len(group_b)

    pooled = (x_a + x_b) / (n_a + n_b)

    se = np.sqrt(
        pooled * (1 - pooled) * (1 / n_a + 1 / n_b)
    )

    z = (x_b / n_b - x_a / n_a) / se

    p_value = 2 * stats.norm.sf(abs(z))

    daily_pvalues.append(p_value)


plt.figure(figsize=(10, 5))
plt.plot(
    range(1, 15),
    daily_pvalues,
    marker="o"
)

plt.axhline(
    0.05,
    linestyle="--",
    label="Nominal alpha = 0.05"
)

plt.xlabel("Experiment day")
plt.ylabel("Cumulative p-value")
plt.title("Daily Cumulative Conversion Test P-values")
plt.xticks(range(1, 15))
plt.ylim(0, max(0.10, max(daily_pvalues) * 1.15))
plt.legend()
plt.tight_layout()
plt.savefig("figures/daily_pvalues.png", dpi=150)
plt.close()


# ------------------------------------------------------------
# COMPLETION
# ------------------------------------------------------------

print("=" * 60)
print("FRESHKART FIGURES GENERATED")
print("=" * 60)

for filename in sorted(os.listdir("figures")):
    if filename.endswith(".png"):
        print(f"Created: figures/{filename}")

print("\nTotal figures:", len([
    f for f in os.listdir("figures") if f.endswith(".png")
]))
