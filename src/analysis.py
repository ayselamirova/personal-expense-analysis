"""Functions that answer the analysis questions (all return DataFrames/Series)."""

import pandas as pd


def spending_by_category(df):
    """Total, average transaction and share (%) of spending per category."""
    summary = df.groupby("category")["amount"].agg(
        total="sum", avg_transaction="mean", transactions="count"
    )
    n_months = df["month"].nunique()
    summary["avg_per_month"] = summary["total"] / n_months
    summary["share_pct"] = 100 * summary["total"] / summary["total"].sum()
    return summary.sort_values("total", ascending=False).round(2)


def monthly_spending(df):
    """Total spending per month with the month-over-month change."""
    monthly = df.groupby("month")["amount"].sum().to_frame("total")
    monthly["mom_change"] = monthly["total"].diff()
    monthly["mom_change_pct"] = 100 * monthly["total"].pct_change()
    return monthly.round(2)


def category_by_month(df):
    """Pivot table: rows = categories, columns = months, values = total AZN."""
    pivot = df.pivot_table(
        index="category", columns="month", values="amount",
        aggfunc="sum", fill_value=0,
    )
    # Order categories by total spending (largest on top)
    order = pivot.sum(axis=1).sort_values(ascending=False).index
    return pivot.loc[order].round(2)


def weekday_vs_weekend(df):
    """
    Compare average DAILY spending on weekdays vs weekends.

    We divide by the number of days (not transactions), because there are
    5 weekdays and only 2 weekend days in a week.
    """
    daily = df.groupby(["date", "is_weekend"])["amount"].sum().reset_index()
    # Include days with zero spending, so averages are fair
    all_days = pd.DataFrame({"date": pd.date_range(df["date"].min(), df["date"].max())})
    all_days["is_weekend"] = all_days["date"].dt.dayofweek >= 5
    daily = all_days.merge(daily, on=["date", "is_weekend"], how="left").fillna({"amount": 0})

    result = daily.groupby("is_weekend")["amount"].agg(avg_per_day="mean", days="count", total="sum")
    result.index = result.index.map({False: "weekday", True: "weekend"})
    return result.round(2)


def weekend_by_category(df):
    """Average daily spending per category, weekday vs weekend."""
    n_weekend_days = df.loc[df["is_weekend"], "date"].dt.normalize().nunique()
    n_weekdays = df.loc[~df["is_weekend"], "date"].dt.normalize().nunique()
    totals = df.pivot_table(index="category", columns="is_weekend",
                            values="amount", aggfunc="sum", fill_value=0)
    result = pd.DataFrame({
        "weekday_per_day": totals[False] / n_weekdays,
        "weekend_per_day": totals[True] / n_weekend_days,
    })
    result["ratio"] = result["weekend_per_day"] / result["weekday_per_day"]
    return result.sort_values("weekend_per_day", ascending=False).round(2)


def spending_by_weekday(df):
    """Average daily spending for each day of the week (Mon..Sun)."""
    order = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]
    daily = df.groupby("date")["amount"].sum().reset_index()
    daily["weekday"] = daily["date"].dt.day_name()
    return daily.groupby("weekday")["amount"].mean().reindex(order).round(2)


def top_recurring_expenses(df, min_months=10, top_n=10):
    """
    Find expenses that repeat almost every month (same description).

    An expense is "recurring" if it appears in at least `min_months`
    different months. Returns the yearly total and average monthly cost.
    """
    grouped = df.groupby(["description", "category"]).agg(
        months_seen=("month", "nunique"),
        transactions=("amount", "count"),
        total=("amount", "sum"),
    )
    recurring = grouped[grouped["months_seen"] >= min_months].copy()
    recurring["avg_per_month"] = recurring["total"] / df["month"].nunique()
    return recurring.sort_values("total", ascending=False).head(top_n).round(2)


def payment_method_summary(df):
    """Total, count, average size and share of card vs cash payments."""
    summary = df.groupby("payment_method")["amount"].agg(
        total="sum", transactions="count", avg_transaction="mean"
    )
    summary["share_pct"] = 100 * summary["total"] / summary["total"].sum()
    return summary.sort_values("total", ascending=False).round(2)


def payment_method_by_category(df):
    """Share (%) of each category paid by card vs cash."""
    table = pd.crosstab(df["category"], df["payment_method"],
                        values=df["amount"], aggfunc="sum", normalize="index")
    return (100 * table).fillna(0).round(1)


def monthly_cost(df, description_contains):
    """Average monthly spending on transactions whose description matches."""
    mask = df["description"].str.contains(description_contains, case=False, regex=True)
    return df.loc[mask, "amount"].sum() / df["month"].nunique()


def estimate_savings(df):
    """
    Estimate monthly savings for a few simple, realistic habit changes.

    Each idea has a clear assumption (e.g. "cut by 50%") so the numbers are
    easy to explain. Returns a DataFrame sorted by estimated saving.
    """
    n_months = df["month"].nunique()
    ideas = []

    # 1) Food delivery: order half as often, cook at home instead
    delivery = monthly_cost(df, "Wolt")
    ideas.append(("Order food delivery 50% less often", delivery, 0.5 * delivery))

    # 2) Coffee to go: make coffee at home on 3 of 5 weekdays
    coffee = monthly_cost(df, "Coffee to go")
    ideas.append(("Make coffee at home 3 days of 5", coffee, 0.6 * coffee))

    # 3) Taxi: replace half of the rides with metro/bus (~0.60 AZN per ride)
    taxi_mask = df["description"].str.contains("Taxi")
    taxi = df.loc[taxi_mask, "amount"].sum() / n_months
    rides = taxi_mask.sum() / n_months
    saving_taxi = 0.5 * taxi - 0.5 * rides * 0.60
    ideas.append(("Replace half of taxi rides with metro/bus", taxi, saving_taxi))

    # 4) Weekend dining out: fixed budget = 25% lower than today
    dining = monthly_cost(df, "Restaurant dinner|Cafe with friends")
    ideas.append(("Weekend dining budget 25% lower", dining, 0.25 * dining))

    # 5) Clothing: cap at 100 AZN per month (spending is very uneven)
    clothing_monthly = df[df["category"] == "clothing"].groupby("month")["amount"].sum()
    clothing_monthly = clothing_monthly.reindex(df["month"].unique(), fill_value=0)
    over_cap = (clothing_monthly - 100).clip(lower=0).sum() / n_months
    ideas.append(("Clothing budget cap of 100 AZN/month", clothing_monthly.mean(), over_cap))

    result = pd.DataFrame(ideas, columns=["idea", "current_per_month", "saving_per_month"])
    return result.sort_values("saving_per_month", ascending=False).round(2).reset_index(drop=True)
