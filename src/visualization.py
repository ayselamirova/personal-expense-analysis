"""Plotting functions. Each function draws one chart and can save it as PNG."""

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

IMAGES_DIR = Path(__file__).resolve().parents[1] / "images"

MAIN_COLOR = "#2a6f97"
ACCENT_COLOR = "#e07a5f"

sns.set_theme(style="whitegrid", font_scale=1.0)


def _save(fig, filename):
    """Save a figure into the images/ folder (if a filename is given)."""
    if filename:
        IMAGES_DIR.mkdir(exist_ok=True)
        fig.savefig(IMAGES_DIR / filename, dpi=150, bbox_inches="tight")


def plot_monthly_trend(monthly, filename=None):
    """Line chart of total spending per month with the yearly average."""
    fig, ax = plt.subplots(figsize=(10, 5))
    x = monthly.index.strftime("%b")
    ax.plot(x, monthly["total"], marker="o", linewidth=2.5, color=MAIN_COLOR)
    avg = monthly["total"].mean()
    ax.axhline(avg, linestyle="--", color="grey", linewidth=1,
               label=f"Monthly average: {avg:,.0f} AZN")
    ax.legend(loc="lower right")
    for xi, yi in zip(x, monthly["total"]):
        ax.annotate(f"{yi:,.0f}", (xi, yi), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=8)
    ax.set_title("Monthly spending, 2025", fontsize=14, weight="bold")
    ax.set_ylabel("AZN")
    ax.set_xlabel("")
    ax.set_ylim(0, monthly["total"].max() * 1.15)
    _save(fig, filename)
    return fig


def plot_category_breakdown(by_category, filename=None):
    """Horizontal bar chart of average monthly spending per category."""
    data = by_category.sort_values("avg_per_month")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh(data.index, data["avg_per_month"], color=MAIN_COLOR)
    for bar, share in zip(bars, data["share_pct"]):
        ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height() / 2,
                f"{bar.get_width():,.0f} AZN ({share:.1f}%)", va="center", fontsize=9)
    ax.set_title("Average monthly spending by category", fontsize=14, weight="bold")
    ax.set_xlabel("AZN per month")
    ax.set_xlim(0, data["avg_per_month"].max() * 1.3)
    _save(fig, filename)
    return fig


def plot_weekday_vs_weekend(by_weekday, filename=None):
    """Bar chart of average daily spending for each day of the week."""
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = [ACCENT_COLOR if d in ("Saturday", "Sunday") else MAIN_COLOR
              for d in by_weekday.index]
    bars = ax.bar(by_weekday.index.str[:3], by_weekday.values, color=colors)
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"{bar.get_height():.0f}", ha="center", fontsize=9)
    ax.set_title("Average spending per day of the week\n(weekend in orange)",
                 fontsize=14, weight="bold")
    ax.set_ylabel("AZN per day")
    _save(fig, filename)
    return fig


def plot_category_month_heatmap(pivot, filename=None):
    """Heatmap of spending per category (rows) and month (columns)."""
    data = pivot.copy()
    data.columns = data.columns.strftime("%b")
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.heatmap(data, annot=True, fmt=".0f", cmap="YlOrRd", linewidths=0.5,
                cbar_kws={"label": "AZN"}, ax=ax, annot_kws={"fontsize": 8})
    ax.set_title("Spending by category and month (AZN)", fontsize=14, weight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("")
    _save(fig, filename)
    return fig


def plot_payment_methods(by_method, filename=None):
    """Pie chart of the share of spending by payment method."""
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(by_method["total"], labels=by_method.index, autopct="%1.1f%%",
           colors=[MAIN_COLOR, ACCENT_COLOR, "#cccccc"][: len(by_method)],
           startangle=90, wedgeprops={"edgecolor": "white"})
    ax.set_title("Card vs cash (share of total AZN)", fontsize=14, weight="bold")
    _save(fig, filename)
    return fig
