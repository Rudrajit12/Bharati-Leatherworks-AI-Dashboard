"""
Generate weekly inventory snapshots to support stock-cover and
dead-stock flagging logic.
"""

import pandas as pd
import numpy as np

np.random.seed(7)

sales_df = pd.read_csv("/home/claude/dashboard_project/sales_transactions.csv", parse_dates=["date"])
product_df = pd.read_csv("/home/claude/dashboard_project/product_catalog.csv")

# Weekly buckets
sales_df["week"] = sales_df["date"].dt.to_period("W-SAT").dt.start_time

weekly_units = sales_df.groupby(["week", "sku_id"])["units_sold"].sum().reset_index()
all_weeks = sorted(sales_df["week"].unique())

inventory_records = []

# trailing sales velocity needed to size reorders proportionally
weekly_units_indexed = weekly_units.set_index(["sku_id", "week"])["units_sold"]

for sku in product_df["sku_id"]:
    # Starting stock level (varies by product type, set deliberately for our patterns)
    if sku == "BAG-003":
        stock = 850  # over-ordered ahead of the "hype" launch, never reordered again
    elif sku == "BAG-001":
        stock = 180  # modest stock, about to be squeezed by rising demand
    elif sku == "WAL-001":
        stock = 300
    else:
        stock = np.random.randint(250, 450)  # healthier starting buffer to avoid noise-driven dips

    recent_sales_history = []  # rolling list of last 4 weeks' units, for sizing reorders

    for week in all_weeks:
        sold_this_week = weekly_units[
            (weekly_units["week"] == week) & (weekly_units["sku_id"] == sku)
        ]["units_sold"].sum()

        recent_sales_history.append(sold_this_week)
        if len(recent_sales_history) > 4:
            recent_sales_history.pop(0)
        avg_recent_velocity = np.mean(recent_sales_history) if recent_sales_history else sold_this_week

        # Restocking logic: reorder when stock falls below ~3 weeks of cover at
        # current velocity, sized to bring stock back to ~8 weeks of cover.
        # This scales with each SKU's own demand instead of a flat unit threshold,
        # so naturally high-velocity SKUs don't get falsely starved during
        # demand surges (which would otherwise look like a stockout-risk signal
        # for almost every product during the festive season).
        reorder_qty = 0
        if sku == "BAG-001":
            # Reorders lag deliberately behind demand growth - this is the
            # genuine "stockout risk" pattern we want surfaced for this SKU.
            if stock < 60:
                reorder_qty = np.random.randint(80, 120)
        elif sku == "BAG-003":
            # No reorders - genuinely dead stock, nobody is managing it.
            reorder_qty = 0
        else:
            reorder_point = max(avg_recent_velocity * 3, 40)
            target_cover = max(avg_recent_velocity * 8, 150)
            if stock < reorder_point:
                reorder_qty = int(max(target_cover - stock, 0))

        stock = max(0, stock - sold_this_week + reorder_qty)

        inventory_records.append({
            "week": week,
            "sku_id": sku,
            "units_sold_this_week": int(sold_this_week),
            "closing_stock": int(stock),
            "reorder_qty": int(reorder_qty),
        })

inventory_df = pd.DataFrame(inventory_records)
inventory_df.to_csv("/home/claude/dashboard_project/weekly_inventory.csv", index=False)

print(f"Generated {len(inventory_df):,} weekly inventory snapshot rows")
print(f"Weeks covered: {len(all_weeks)}")
print("\nSaved: weekly_inventory.csv")
