from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


INPUT = Path("supermarket_sales_case_study.csv")
OUT = Path("supermarket_case_study_outputs")
OUT.mkdir(exist_ok=True)

df = pd.read_csv(INPUT)

audit = [
    {"step": "Initial load", "rows_after_step": len(df), "rows_removed_in_step": 0}
]

before = len(df)

df = df.drop_duplicates().copy()

audit.append(
    {
        "step": "Drop exact duplicate rows",
        "rows_after_step": len(df),
        "rows_removed_in_step": before - len(df),
    }
)

before = len(df)
df = df.drop_duplicates(subset=["Invoice ID"], keep="last").copy()


audit.append(
    {
        "step": "Keep last row per Invoice ID",
        "rows_after_step": len(df),
        "rows_removed_in_step": before - len(df),
    }
)

for c in df.select_dtypes(include=["object"]).columns:
    df[c] = df[c].map(lambda x: x.strip() if isinstance(x, str) else x)


def standardize(s, m):
    return s.astype("string").str.strip().str.lower().map(m).fillna(s)

df["Gender"] = standardize(
    df["Gender"], {"male": "Male", "m": "Male", "female": "Female", "f": "Female"}
)

df["Payment"] = standardize(
    df["Payment"],
    {
        "cash": "Cash",
        "credit card": "Credit card",
        "creditcard": "Credit card",
        "credit-card": "Credit card",
        "ewallet": "Ewallet",
        "e-wallet": "Ewallet",
        "e wallet": "Ewallet",
    },
)

audit.append(
    {"step": "Standardise text", "rows_after_step": len(df), "rows_removed_in_step": 0}
)

df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").abs()

audit.append(
    {"step": "Absolute Quantity", "rows_after_step": len(df), "rows_removed_in_step": 0}
)


def parse_date(v):
    if pd.isna(v) or not str(v).strip():
        return pd.NaT
    d = pd.to_datetime(str(v).strip(), format="%m/%d/%Y", errors="coerce")
    return (
        d
        if pd.notna(d)
        else pd.to_datetime(str(v).strip(), format="%d-%m-%Y", errors="coerce")
    )

df["Date"] = df["Date"].map(parse_date)

audit.append(
    {"step": "Parse mixed dates", "rows_after_step": len(df), "rows_removed_in_step": 0}
)

df["Unit price"] = pd.to_numeric(df["Unit price"], errors="coerce")

df["Total"] = pd.to_numeric(df["Total"], errors="coerce")

expected = df["Quantity"] * df["Unit price"] * 1.05

bad = df["Total"].isna() | ((df["Total"] - expected).abs() > 0.50)

print("Totals corrected:", int(bad.sum()))

df.loc[bad, "Total"] = expected.loc[bad]

audit.append(
    {
        "step": "Correct Total if off by > 0.50",
        "rows_after_step": len(df),
        "rows_removed_in_step": 0,
    }
)

df["Customer type"] = df["Customer type"].fillna("Unknown")

df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")

df["Rating"] = df["Rating"].fillna(df["Rating"].median())

before = len(df)
df = df.dropna(subset=["Date"]).copy()

audit.append(
    {
        "step": "Drop rows without date",
        "rows_after_step": len(df),
        "rows_removed_in_step": before - len(df),
    }
)

df["Year"] = df["Date"].dt.year

df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)

df["Day of week"] = df["Date"].dt.day_name()

t = pd.to_datetime(df["Time"].astype(str).str.strip(), format="%H:%M", errors="coerce")

miss = t.isna()

if miss.any():
    t.loc[miss] = pd.to_datetime(
        df.loc[miss, "Time"].astype(str).str.strip(),
        format="%H:%M:%S",
        errors="coerce",
    )

df["Hour"] = t.dt.hour


def bucket(h):
    if pd.isna(h):
        return "Unknown"
    h = int(h)
    if 10 <= h < 13:
        return "Morning"
    if 13 <= h < 17:
        return "Afternoon"
    if 17 <= h < 21:
        return "Evening"
    return "Outside trading hours"

df["Trading bucket"] = df["Hour"].map(bucket)

pd.DataFrame(audit).to_csv(OUT / "cleaning_audit_trail.csv", index=False)

df.to_csv(OUT / "supermarket_sales_clean.csv", index=False)

hours = {"Morning": 3, "Afternoon": 4, "Evening": 4}

b = (
    df[df["Trading bucket"].isin(hours)]
    .groupby(["Branch", "Trading bucket"])
    .size()
    .rename("Transactions")
    .reset_index()
)

b["Hours in bucket"] = b["Trading bucket"].map(hours)
b["Transactions per hour"] = b["Transactions"] / b["Hours in bucket"]

b.to_csv(OUT / "transactions_by_trading_bucket.csv", index=False)

quarters = [f"{y}Q{q}" for y in (2023, 2024) for q in range(1, 5)]

branches = sorted(df["Branch"].dropna().unique())

rev = df.groupby(["Branch", "Quarter"])["Total"].sum()

idx = pd.MultiIndex.from_product([branches, quarters], names=["Branch", "Quarter"])

q = rev.reindex(idx, fill_value=0).reset_index(name="Revenue")

q["Target"] = 100000
q["Variance"] = q["Revenue"] - q["Target"]

q["% of target"] = q["Revenue"] / q["Target"] * 100
q["Hit"] = q["Revenue"] >= q["Target"]

q.to_csv(OUT / "branch_quarterly_targets.csv", index=False)

s = (
    q.groupby("Branch")
    .agg(
        Average_quarterly_revenue=("Revenue", "mean"),
        Quarters_hit=("Hit", "sum"),
        Quarters_observed=("Quarter", "nunique"),
    )
    .reset_index()
)

best = q.loc[
    q.groupby("Branch")["Revenue"].idxmax(), ["Branch", "Quarter", "Revenue"]
].rename(
    columns={"Quarter": "Best quarter", "Revenue": "Best-quarter revenue"}
)

worst = q.loc[
    q.groupby("Branch")["Revenue"].idxmin(), ["Branch", "Quarter", "Revenue"]
].rename(
    columns={"Quarter": "Worst quarter", "Revenue": "Worst-quarter revenue"}
)

s = s.merge(best, on="Branch").merge(worst, on="Branch")

yearly = df.groupby(["Branch", "Year"])["Total"].sum().unstack(fill_value=0)

g = []

for br in branches:
    a = (
        float(yearly.loc[br, 2023])
        if br in yearly.index and 2023 in yearly.columns
        else 0
    )
    z = (
        float(yearly.loc[br, 2024])
        if br in yearly.index and 2024 in yearly.columns
        else 0
    )
    g.append(
        {
            "Branch": br,
            "2023 revenue": a,
            "2024 revenue": z,
            "YoY growth %": (z / a - 1) * 100 if a else np.nan,
        }
    )

s.merge(pd.DataFrame(g), on="Branch").to_csv(OUT / "branch_summary.csv", index=False)

order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

span = pd.date_range(
    df["Date"].min().normalize(), df["Date"].max().normalize(), freq="D"
)

occ = pd.Series(span.day_name()).value_counts()

w = (
    df.groupby("Day of week")
    .size()
    .reindex(order, fill_value=0)
    .rename("Transactions")
    .reset_index()
)

w["Number of those weekdays in date range"] = (
    w["Day of week"].map(occ).fillna(0).astype(int)
)

w["Average transactions per day"] = w["Transactions"] / w[
    "Number of those weekdays in date range"
].replace(0, np.nan)

w.to_csv(OUT / "weekday_busy_times.csv", index=False)

h = df.dropna(subset=["Hour"])
h = h[(h["Hour"] >= 10) & (h["Hour"] < 21)]

heat = (
    h.groupby(["Day of week", "Hour"])
    .size()
    .unstack(fill_value=0)
    .div(occ, axis=0)
    .reindex(index=order, columns=range(10, 21), fill_value=0)
    .fillna(0)
)

heat.to_csv(OUT / "weekday_hour_heatmap_data.csv")

fig, ax = plt.subplots(figsize=(12, 5))
im = ax.imshow(heat.values, aspect="auto")

ax.set_xticks(range(11))
ax.set_xticklabels(range(10, 21))
ax.set_yticks(range(7))
ax.set_yticklabels(order)

ax.set_xlabel("Hour")
ax.set_ylabel("Weekday")
ax.set_title("Average transactions by weekday and hour")

fig.colorbar(im, ax=ax, label="Average transactions")
fig.tight_layout()
fig.savefig(OUT / "weekday_hour_heatmap.png", dpi=160)
plt.close(fig)

fig, ax = plt.subplots(figsize=(12, 6))

for br in branches:
    z = q[q["Branch"] == br]
    ax.plot(z["Quarter"], z["Revenue"], marker="o", label=f"Branch {br}")
ax.axhline(100000, linestyle="--", label="$100,000 target")
ax.set_xlabel("Quarter")
ax.set_ylabel("Revenue")

ax.set_title("Quarterly revenue by branch vs target")
ax.tick_params(axis="x", rotation=45)
ax.legend()

fig.tight_layout()
fig.savefig(OUT / "quarterly_revenue_by_branch.png", dpi=160)
plt.close(fig)

total = df["Total"].sum()
bt = q.groupby("Branch")["Revenue"].sum()
top = bt.idxmax()
hit = int(q["Hit"].sum())
br = q.loc[q["Revenue"].idxmax()]
busy = w.loc[w["Average transactions per day"].idxmax()]

lines = [
    (
        f"1. Cleaned dataset contains {len(df):,} transactions and total revenue of "
        f"{total:,.2f}."
    ),
    f"2. Branch {top} generated the highest total revenue: {bt.max():,.2f}.",
    f"3. {hit} of {len(q)} branch-quarter periods met or exceeded the 100,000 target.",
    (
        f"4. Highest branch-quarter revenue was {br['Revenue']:,.2f} for Branch "
        f"{br['Branch']} in {br['Quarter']}."
    ),
    (
        f"5. Busiest average weekday was {busy['Day of week']} with "
        f"{busy['Average transactions per day']:.2f} transactions per day."
    ),
]

(OUT / "management_summary.txt").write_text("\\n".join(lines), encoding="utf-8")

print("\\n".join(lines))
