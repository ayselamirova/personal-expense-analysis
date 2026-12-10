# Personal Expense Analysis

An end-to-end analysis of one year of personal transactions in AZN: from cleaning a messy
export to finding spending patterns and turning them into concrete saving opportunities.
The project uses pandas for cleaning and aggregation, matplotlib/seaborn for charts, and
shows that five small habit changes could save about **272 AZN per month**.

## Dataset

> ⚠️ **The data is synthetic.** It was generated with [`src/generate_data.py`](src/generate_data.py)
> (fixed random seed, fully reproducible). No real personal or bank data is used.

The file [`data/transactions.csv`](data/transactions.csv) contains **1,150 rows** of
transactions from **1 Jan 2025 to 31 Dec 2025** for an imaginary young professional in Baku.

| Column | Description |
|---|---|
| `date` | Transaction date (YYYY-MM-DD) |
| `amount` | Amount in AZN |
| `category` | One of 10 categories: groceries, transport, cafes/restaurants, utilities, mobile/internet, clothing, entertainment, education, health, other |
| `payment_method` | `card` or `cash` |
| `description` | Merchant / short note (e.g. "Bravo supermarket", "Taxi (Bolt)") |

The generator builds in realistic patterns: monthly bills on fixed days, higher utility bills
in winter (heating), more eating out and entertainment on weekends, education costs in September.
It also adds **messy entries on purpose** so cleaning is a real step: 18 duplicate rows,
missing values (amount, category, payment method, description), and inconsistent spelling
such as `Groceries`, `grocery`, `" groceries "`, `transportation`, `CASH`.

## Tools

- **Python 3.10+**
- **pandas**: loading, cleaning, `groupby`, `pivot_table`, `crosstab`
- **numpy**: random data generation
- **matplotlib / seaborn**: charts
- **Jupyter**: the full analysis with explanations

## Project structure

```
personal-expense-analysis/
├── data/transactions.csv          # raw synthetic dataset
├── notebooks/expense_analysis.ipynb  # main analysis (executed, outputs saved)
├── src/
│   ├── generate_data.py           # creates the synthetic dataset
│   ├── data_processing.py         # load_data(), clean_data()
│   ├── analysis.py                # aggregation and savings functions
│   └── visualization.py           # plotting functions (save PNGs to images/)
├── images/                        # charts used in this README
├── requirements.txt
└── LICENSE
```

## Key findings

- **Average spending is 1,420 AZN per month** (17,046 AZN for the year). The cheapest month was
  April (1,148 AZN) and the most expensive was August (1,822 AZN, +664 AZN vs July, +58.9%).
- **Cafes/restaurants (27.1%) and groceries (25.4%) are more than half of all spending**:
  384 and 360 AZN per month on average.
- **Weekends cost 2.3× more per day**: 78.70 AZN on an average weekend day vs 33.95 AZN on a weekday.
  The gap comes mostly from eating out (28.40 vs 6.35 AZN per day) and entertainment.
- **August is the peak because of summer leisure**, not bills: cafes (+117 AZN), entertainment (+107 AZN)
  and groceries (+105 AZN) above their monthly averages. Fixed bills (internet, mobile) stay flat at 40 AZN.
- **Recurring habits add up**: food delivery (120 AZN/month), taxi (111 AZN/month) and
  coffee to go (89 AZN/month) appear in all 12 months, and cost more than all utility bills together (57 AZN/month).
- **72.5% of spending is paid by card, 26.6% in cash.** Cash payments are larger on average (19.78 vs 13.93 AZN)
  and dominate entertainment and "other", which makes those categories harder to track.

![Monthly spending trend](images/monthly_trend.png)

![Spending by category](images/category_breakdown.png)

![Weekday vs weekend spending](images/weekday_vs_weekend.png)

![Category by month heatmap](images/category_month_heatmap.png)

## Saving opportunities

Each estimate uses one simple, stated assumption (see `estimate_savings()` in [`src/analysis.py`](src/analysis.py)):

| Idea | Current (AZN/month) | Estimated saving (AZN/month) |
|---|---:|---:|
| Cap clothing at 100 AZN per month | 130.44 | **63.43** |
| Order food delivery 50% less often | 120.40 | **60.20** |
| Make coffee at home 3 of 5 weekdays | 89.34 | **53.61** |
| Replace half of taxi rides with metro/bus (~0.60 AZN/ride) | 111.17 | **52.56** |
| Set a weekend dining budget 25% lower | 170.11 | **42.53** |
| **Total** | | **≈ 272 AZN/month (19% of spending, ~3,270 AZN/year)** |

## How to run

```bash
git clone https://github.com/ayselamirova/personal-expense-analysis.git
cd personal-expense-analysis
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# (optional) re-create the synthetic dataset
python src/generate_data.py

# open the analysis
jupyter notebook notebooks/expense_analysis.ipynb
```

## What I learned

- Cleaning takes real thought: deciding to **drop** rows without an amount but **keep** rows with a
  missing category (as `other`) changes the totals, so each choice should be explained.
- Averages need the right denominator: comparing weekdays and weekends **per day** (including
  zero-spend days) is fair; comparing totals is not, since there are 5 weekdays and 2 weekend days.
- A heatmap is a quick way to see *which* category drives a monthly peak.
- Putting logic in small functions in `src/` keeps the notebook readable and makes the analysis
  reusable: with a real bank export, only the CSV file would change.

## License

[MIT](LICENSE)
