"""
Build the supporting aggregate tables that power the chart visuals
in Looker Studio (separate from the insights_feed which powers the
decision/flags table).
"""

import pandas as pd

sales_df = pd.read_csv("/home/claude/dashboard_project/sales_transactions.csv", parse_dates=["date"])
inventory_df = pd.read_csv("/home/claude/dashboard_project/weekly_inventory.csv", parse_dates=["week"])
product_df = pd.read_csv("/home/claude/dashboard_project/product_catalog.csv")

sales_df["month"] = sales_df["date"].dt.to_period("M").dt.start_time
sales_df["week"] = sales_df["date"].dt.to_period("W-SAT").dt.start_time

# -----------------------------------------------------------------
# 1. Monthly summary (for the headline trend chart + scorecards)
# -----------------------------------------------------------------
monthly_summary = sales_df.groupby("month").agg(
    revenue=("revenue", "sum"),
    cogs=("cogs", "sum"),
    gross_margin=("gross_margin", "sum"),
    units_sold=("units_sold", "sum"),
).reset_index()
monthly_summary["margin_pct"] = (monthly_summary["gross_margin"] / monthly_summary["revenue"] * 100).round(2)
monthly_summary["month"] = monthly_summary["month"].dt.strftime("%Y-%m-%d")
monthly_summary.to_csv("/home/claude/dashboard_project/agg_monthly_summary.csv", index=False)

# -----------------------------------------------------------------
# 2. Category x Month performance (for category trend chart)
# -----------------------------------------------------------------
category_monthly = sales_df.groupby(["month", "category"]).agg(
    revenue=("revenue", "sum"),
    gross_margin=("gross_margin", "sum"),
    units_sold=("units_sold", "sum"),
).reset_index()
category_monthly["margin_pct"] = (category_monthly["gross_margin"] / category_monthly["revenue"] * 100).round(2)
category_monthly["month"] = category_monthly["month"].dt.strftime("%Y-%m-%d")
category_monthly.to_csv("/home/claude/dashboard_project/agg_category_monthly.csv", index=False)

# -----------------------------------------------------------------
# 3. Channel x Month performance (for channel mix chart)
# -----------------------------------------------------------------
channel_monthly = sales_df.groupby(["month", "channel"]).agg(
    revenue=("revenue", "sum"),
    gross_margin=("gross_margin", "sum"),
    units_sold=("units_sold", "sum"),
).reset_index()
channel_monthly["margin_pct"] = (channel_monthly["gross_margin"] / channel_monthly["revenue"] * 100).round(2)
channel_monthly["month"] = channel_monthly["month"].dt.strftime("%Y-%m-%d")
channel_monthly.to_csv("/home/claude/dashboard_project/agg_channel_monthly.csv", index=False)

# -----------------------------------------------------------------
# 4. SKU-level summary table (for the product performance table/scatter)
# -----------------------------------------------------------------
latest_week = inventory_df["week"].max()
sku_summary = sales_df.groupby(["sku_id", "product_name", "category"]).agg(
    total_revenue=("revenue", "sum"),
    total_units=("units_sold", "sum"),
    total_margin=("gross_margin", "sum"),
).reset_index()
sku_summary["margin_pct"] = (sku_summary["total_margin"] / sku_summary["total_revenue"] * 100).round(2)

latest_stock = inventory_df[inventory_df["week"] == latest_week][["sku_id", "closing_stock"]]
sku_summary = sku_summary.merge(latest_stock, on="sku_id", how="left")
sku_summary.to_csv("/home/claude/dashboard_project/agg_sku_summary.csv", index=False)

# -----------------------------------------------------------------
# 5. Weekly inventory + sales combined (for stock-cover visual)
# -----------------------------------------------------------------
inv_with_names = inventory_df.merge(
    product_df[["sku_id", "product_name", "category"]], on="sku_id", how="left"
)
inv_with_names["week"] = inv_with_names["week"].dt.strftime("%Y-%m-%d")
inv_with_names.to_csv("/home/claude/dashboard_project/agg_weekly_inventory.csv", index=False)

print("Saved aggregate tables:")
print("  - agg_monthly_summary.csv")
print("  - agg_category_monthly.csv")
print("  - agg_channel_monthly.csv")
print("  - agg_sku_summary.csv")
print("  - agg_weekly_inventory.csv")
print(f"\nLatest week in data: {latest_week.date()}")
print(f"Total HIGH severity flags: {pd.read_csv('/home/claude/dashboard_project/insights_feed.csv').query('severity==\"HIGH\"').shape[0]}")
