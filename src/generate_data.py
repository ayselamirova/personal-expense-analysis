"""
Generate a SYNTHETIC dataset of personal transactions (12 months, AZN).

The data is fake but designed to look realistic:
- fixed monthly bills (utilities, mobile/internet, gym, subscriptions)
- daily small purchases (groceries, transport, cafes)
- more spending on weekends (cafes, entertainment)
- seasonal effects (higher utilities in winter, clothing in spring/autumn,
  education costs in September, more entertainment in summer/December)
- a few "messy" rows on purpose: missing values, inconsistent category
  spelling and duplicated transactions, so the cleaning step is meaningful.

Run from the repository root:
    python src/generate_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
START_DATE = "2025-01-01"
END_DATE = "2025-12-31"
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "data" / "transactions.csv"


def _add(rows, date, amount, category, method, description):
    """Append one transaction to the list of rows."""
    rows.append(
        {
            "date": date,
            "amount": round(float(amount), 2),
            "category": category,
            "payment_method": method,
            "description": description,
        }
    )


def generate_transactions(seed=SEED):
    """Create a clean DataFrame of synthetic transactions for one year."""
    rng = np.random.default_rng(seed)
    rows = []
    days = pd.date_range(START_DATE, END_DATE, freq="D")

    for day in days:
        month = day.month
        is_weekend = day.dayofweek >= 5  # Saturday = 5, Sunday = 6

        # ---- Monthly fixed bills -------------------------------------------
        if day.day == 3:
            # Electricity + gas: higher in winter months (heating)
            winter = month in (1, 2, 12)
            cold = month in (3, 11)
            gas = rng.normal(55 if winter else 38 if cold else 18, 4)
            _add(rows, day, gas, "utilities", "card", "Azerigas bill")
            electricity = rng.normal(32 if winter else 24, 3)
            _add(rows, day, electricity, "utilities", "card", "Azerishiq bill")
        if day.day == 5:
            _add(rows, day, 6.5, "utilities", "card", "Water bill")
        if day.day == 7:
            _add(rows, day, 25, "mobile/internet", "card", "Home internet")
        if day.day == 10:
            _add(rows, day, 15, "mobile/internet", "card", "Mobile plan")
        if day.day == 12:
            _add(rows, day, 9.99, "entertainment", "card", "Streaming subscription")
            _add(rows, day, 5.99, "entertainment", "card", "Music subscription")
        if day.day == 1:
            _add(rows, day, 60, "health", "card", "Gym membership")

        # ---- Groceries: most days, bigger basket on weekends ---------------
        if rng.random() < 0.75:
            base = 24 if is_weekend else 10
            _add(rows, day, abs(rng.normal(base, base * 0.35)) + 2,
                 "groceries", rng.choice(["card", "cash"], p=[0.7, 0.3]),
                 rng.choice(["Bravo supermarket", "Araz market", "Bazarstore",
                             "Local bakery", "Green market"]))

        # ---- Transport: metro/bus on weekdays, taxi sometimes -------------
        if not is_weekend:
            _add(rows, day, 1.2, "transport", "card", "Metro round trip (BakuCard)")
            if rng.random() < 0.25:
                _add(rows, day, abs(rng.normal(7, 2)) + 3, "transport", "card",
                     "Taxi (Bolt)")
        elif rng.random() < 0.55:
            _add(rows, day, abs(rng.normal(9, 3)) + 3, "transport", "card",
                 "Taxi (Bolt)")

        # ---- Cafes/restaurants: daily coffee + weekend dining out ----------
        if not is_weekend and rng.random() < 0.55:
            _add(rows, day, abs(rng.normal(5.5, 1.2)) + 2, "cafes/restaurants",
                 rng.choice(["card", "cash"], p=[0.6, 0.4]), "Coffee to go")
        if is_weekend and rng.random() < 0.7:
            _add(rows, day, abs(rng.normal(30, 10)) + 8, "cafes/restaurants",
                 rng.choice(["card", "cash"], p=[0.6, 0.4]),
                 rng.choice(["Restaurant dinner", "Cafe with friends",
                             "Food delivery (Wolt)"]))
        elif not is_weekend and rng.random() < 0.12:
            _add(rows, day, abs(rng.normal(18, 6)) + 5, "cafes/restaurants",
                 "card", "Food delivery (Wolt)")

        # ---- Entertainment: weekends, more in summer and December ---------
        ent_prob = 0.35 if month in (6, 7, 8, 12) else 0.2
        if is_weekend and rng.random() < ent_prob:
            _add(rows, day, abs(rng.normal(25, 10)) + 5, "entertainment",
                 rng.choice(["card", "cash"], p=[0.5, 0.5]),
                 rng.choice(["Cinema", "Concert ticket", "Bowling",
                             "Boulevard rides"]))

        # ---- Clothing: occasional, seasonal peaks -------------------------
        cloth_prob = 0.12 if month in (3, 4, 9, 10, 11) else 0.04
        if rng.random() < cloth_prob:
            _add(rows, day, abs(rng.normal(70, 30)) + 15, "clothing", "card",
                 rng.choice(["LC Waikiki", "Zara", "Shoes store",
                             "Online order (Trendyol)"]))

        # ---- Education: books, courses; September is the peak -------------
        if month == 9 and day.day == 15:
            _add(rows, day, 120, "education", "card", "Online course (Coursera)")
        if rng.random() < (0.10 if month in (9, 10) else 0.03):
            _add(rows, day, abs(rng.normal(15, 6)) + 3, "education",
                 rng.choice(["card", "cash"], p=[0.5, 0.5]),
                 rng.choice(["Books", "Printing & copies", "Stationery"]))

        # ---- Health: pharmacy now and then --------------------------------
        if rng.random() < 0.06:
            _add(rows, day, abs(rng.normal(18, 8)) + 3, "health",
                 rng.choice(["card", "cash"], p=[0.6, 0.4]), "Pharmacy")
        if rng.random() < 0.008:
            _add(rows, day, abs(rng.normal(50, 15)) + 20, "health", "card",
                 "Doctor visit")

        # ---- Other: gifts, haircut, small items ---------------------------
        if rng.random() < 0.07:
            _add(rows, day, abs(rng.normal(20, 12)) + 3, "other",
                 rng.choice(["card", "cash"], p=[0.5, 0.5]),
                 rng.choice(["Gift", "Haircut", "Household items",
                             "Cash withdrawal fee"]))

    df = pd.DataFrame(rows)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    return df


def add_messy_entries(df, seed=SEED):
    """Inject realistic data-quality problems so cleaning is needed."""
    rng = np.random.default_rng(seed + 1)
    df = df.copy()

    # 1) Inconsistent category spelling (typing mistakes, different casing)
    variants = {
        "groceries": ["Groceries", "grocery", " groceries "],
        "cafes/restaurants": ["Cafes/Restaurants", "cafe", "restaurants"],
        "transport": ["Transport", "transportation"],
        "mobile/internet": ["Mobile/Internet", "internet"],
        "entertainment": ["Entertainment "],
    }
    for correct, wrong_list in variants.items():
        idx = df.index[df["category"] == correct]
        chosen = rng.choice(idx, size=min(12, len(idx)), replace=False)
        df.loc[chosen, "category"] = rng.choice(wrong_list, size=len(chosen))

    # 2) Inconsistent payment method spelling
    idx = rng.choice(df.index, size=25, replace=False)
    df.loc[idx, "payment_method"] = rng.choice(["Card", "CASH", "card "], size=25)

    # 3) Missing values
    df.loc[rng.choice(df.index, size=15, replace=False), "category"] = np.nan
    df.loc[rng.choice(df.index, size=10, replace=False), "payment_method"] = np.nan
    df.loc[rng.choice(df.index, size=6, replace=False), "amount"] = np.nan
    df.loc[rng.choice(df.index, size=20, replace=False), "description"] = np.nan

    # 4) Exact duplicate rows (e.g. a bank export that repeated rows)
    dupes = df.sample(n=18, random_state=seed)
    df = pd.concat([df, dupes], ignore_index=True)

    # Shuffle so the file is not perfectly sorted, like a real export
    df = df.sample(frac=1, random_state=seed).reset_index(drop=True)
    return df


def main():
    """Generate the dataset and save it to data/transactions.csv."""
    df = add_messy_entries(generate_transactions())
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved {len(df)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
