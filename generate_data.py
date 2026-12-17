
import numpy as np
import pandas as pd


def generate_dataset():
    # Fixed seed for reproducibility
    rng = np.random.default_rng(42)

    n = 30_000

    # 1. Visit day: days 1 through 14
    visit_day = rng.integers(1, 15, n)

    # 2. Device assignment
    device = np.where(
        rng.random(n) < 0.65,
        "mobile",
        "desktop"
    )

    # 3. Experiment group assignment
    group = np.where(
        rng.random(n) < 0.5,
        "A",
        "B"
    )

    # 4. Conversion probability based on group and device
    p_conv = np.where(
        group == "A",
        np.where(device == "mobile", 0.09, 0.12),
        np.where(device == "mobile", 0.10, 0.125)
    )

    converted = (
        rng.random(n) < p_conv
    ).astype(int)

    # 5. Order value (EGP)
    order_value_egp = np.where(
        converted == 1,
        rng.lognormal(5.9, 0.5, n),
        0
    ).round(2)

    # 6. Refund status
    refunded = np.where(
        converted == 1,
        rng.random(n) < np.where(
            group == "A",
            0.05,
            0.065
        ),
        False
    ).astype(int)

    # 7. Page-load time
    # Both gamma arrays are drawn to preserve the specified RNG sequence.
    page_load_seconds = np.where(
        group == "A",
        rng.gamma(4, 0.6, n),
        rng.gamma(4, 0.625, n)
    ).round(2)

    # 8. User IDs
    user_id = np.arange(1, n + 1)

    # Build the original dataset
    df = pd.DataFrame({
        "user_id": user_id,
        "visit_day": visit_day,
        "device": device,
        "group": group,
        "converted": converted,
        "order_value_egp": order_value_egp,
        "refunded": refunded,
        "page_load_seconds": page_load_seconds
    })

    # Add 150 exact duplicate rows to simulate a logging error
    duplicates = df.sample(
        n=150,
        random_state=1
    )

    df = pd.concat(
        [df, duplicates],
        ignore_index=True
    )

    # Save the generated dataset
    df.to_csv("checkout_ab_test.csv", index=False)

    print("=" * 60)
    print("FRESHKART CHECKOUT A/B - DATA GENERATION")
    print("=" * 60)

    print(f"\nDataset shape: {df.shape}")
    print(f"Original users: {n:,}")
    print(f"Added duplicate rows: {len(duplicates):,}")
    print(f"Total rows: {len(df):,}")
    print(f"Number of columns: {len(df.columns)}")

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nDuplicate rows:", df.duplicated().sum())

    print("\nSaved successfully: checkout_ab_test.csv")


if __name__ == "__main__":
    generate_dataset()
