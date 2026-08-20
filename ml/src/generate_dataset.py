"""Generate synthetic development transactions; this is not real payment data."""

from pathlib import Path

import numpy as np
import pandas as pd


def generate_dataset(output_path: Path | None = None, rows: int = 10_000, seed: int = 42) -> Path:
    target = output_path or Path(__file__).resolve().parents[2] / "data" / "synthetic_transactions.csv"
    target.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    merchant_categories = np.array(["Electronics", "Food & Dining", "Travel", "Groceries", "Digital Goods", "Utilities"])
    payment_methods = np.array(["Card", "UPI", "Wallet", "Netbanking"])
    locations = np.array(["Mumbai", "Bengaluru", "Delhi", "Pune", "Chennai", "Kolkata"])
    timestamps = pd.Timestamp("2026-01-01", tz="UTC") + pd.to_timedelta(rng.integers(0, 365 * 24 * 60, size=rows), unit="m")
    average_amount = rng.lognormal(mean=7.15, sigma=0.62, size=rows).clip(250, 20_000)
    amount = (average_amount * rng.lognormal(mean=0, sigma=0.55, size=rows)).clip(50, 100_000)
    account_age = rng.integers(1, 1_800, size=rows)
    failed_attempts = rng.poisson(0.45, size=rows).clip(0, 8)
    recent_transactions = rng.poisson(1.3, size=rows).clip(0, 12)
    transactions_last_hour = (recent_transactions + rng.poisson(3.0, size=rows)).clip(0, 30)
    device_change = rng.random(rows) < 0.13
    location_change = rng.random(rows) < 0.10
    distance_from_normal_location = (rng.gamma(1.5, 18, size=rows) + location_change * rng.gamma(2.2, 95, size=rows)).clip(0, 2_000)
    chargebacks = rng.poisson(0.16, size=rows).clip(0, 4)
    digital_goods = merchant_categories[rng.integers(0, len(merchant_categories), size=rows)]
    payment_method = payment_methods[rng.integers(0, len(payment_methods), size=rows)]
    hour = timestamps.hour.to_numpy()
    unusual_amount = amount / average_amount
    unusual_time = (hour < 5) | (hour > 23)
    new_account = account_age < 21
    # Fraud is probabilistic and affected by several interacting behaviours; no input reveals its label.
    log_odds = (-5.3 + 1.0 * np.clip(unusual_amount - 1.8, 0, 5) + 0.62 * failed_attempts
                + 0.26 * recent_transactions + 0.11 * transactions_last_hour + 1.05 * device_change
                + 0.76 * location_change + 0.005 * distance_from_normal_location + 0.95 * chargebacks
                + 0.78 * new_account + 0.45 * (digital_goods == "Digital Goods") + 0.32 * unusual_time
                + 0.55 * (device_change & location_change) + rng.normal(0, 0.25, size=rows))
    fraud_probability = 1 / (1 + np.exp(-log_odds))
    dataframe = pd.DataFrame({
        "transaction_id": [f"txn_syn_{index:06}" for index in range(1, rows + 1)],
        "user_id": [f"usr_{value:05}" for value in rng.integers(1, 1_201, size=rows)],
        "amount": amount.round(2), "timestamp": timestamps.astype(str),
        "merchant_category": digital_goods, "payment_method": payment_method,
        "device_id": [f"dev_{value:05}" for value in rng.integers(1, 2_001, size=rows)],
        "location": locations[rng.integers(0, len(locations), size=rows)], "account_age": account_age,
        "failed_attempts": failed_attempts, "transactions_last_10min": recent_transactions,
        "transactions_last_hour": transactions_last_hour,
        "average_transaction_amount": average_amount.round(2), "device_change": device_change,
        "location_change": location_change, "distance_from_normal_location": distance_from_normal_location.round(2),
        "unusual_transaction_time": unusual_time, "new_account_indicator": new_account,
        "previous_chargebacks": chargebacks,
        "fraud_label": rng.binomial(1, fraud_probability),
    })
    dataframe.to_csv(target, index=False)
    return target


if __name__ == "__main__":
    print(generate_dataset())
