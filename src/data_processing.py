"""Functions to load and clean the transactions dataset."""

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "transactions.csv"

# The 10 official categories used in the analysis
VALID_CATEGORIES = [
    "groceries", "transport", "cafes/restaurants", "utilities",
    "mobile/internet", "clothing", "entertainment", "education",
    "health", "other",
]

# Map the misspelled / alternative names to the official categories
CATEGORY_FIXES = {
    "grocery": "groceries",
    "cafe": "cafes/restaurants",
    "restaurants": "cafes/restaurants",
    "transportation": "transport",
    "internet": "mobile/internet",
}


def load_data(path=DATA_PATH):
    """Read the raw CSV file and parse the date column."""
    return pd.read_csv(path, parse_dates=["date"])


def clean_data(df, verbose=True):
    """
    Clean the raw transactions.

    Steps:
    1. Remove exact duplicate rows.
    2. Normalise text columns (strip spaces, lower case) and fix category names.
    3. Drop rows without an amount (we cannot analyse them).
    4. Fill missing category / payment method / description with "other" or
       "unknown" so the rows are still counted in the totals.
    5. Add helper columns: month, weekday name and weekend flag.

    Returns a new cleaned DataFrame; the original is not modified.
    """
    df = df.copy()
    report = {"rows_raw": len(df)}

    # 1. Duplicates
    report["duplicates_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()

    # 2. Normalise text
    df["category"] = df["category"].str.strip().str.lower().replace(CATEGORY_FIXES)
    df["payment_method"] = df["payment_method"].str.strip().str.lower()
    df["description"] = df["description"].str.strip()

    # 3. Missing amounts -> drop
    report["missing_amount_dropped"] = int(df["amount"].isna().sum())
    df = df.dropna(subset=["amount"])

    # 4. Fill other missing values
    report["missing_category_filled"] = int(df["category"].isna().sum())
    report["missing_payment_filled"] = int(df["payment_method"].isna().sum())
    df["category"] = df["category"].fillna("other")
    df["payment_method"] = df["payment_method"].fillna("unknown")
    df["description"] = df["description"].fillna("Unknown")

    # Safety check: every category must now be one of the official ones
    unknown = set(df["category"]) - set(VALID_CATEGORIES)
    assert not unknown, f"Unexpected categories left: {unknown}"

    # 5. Helper columns for the analysis
    df["month"] = df["date"].dt.to_period("M")
    df["weekday"] = df["date"].dt.day_name()
    df["is_weekend"] = df["date"].dt.dayofweek >= 5

    df = df.sort_values("date").reset_index(drop=True)
    report["rows_clean"] = len(df)

    if verbose:
        for key, value in report.items():
            print(f"{key:>25}: {value}")
    return df
