"""
Synthetic data generator for a leather goods manufacturer
(B2B + D2C hybrid — mirrors a real Fex-Stock-type business)

Business case:
- "Bharati Leatherworks" — mid-size leather goods manufacturer
- Sells via 2 channels: B2B (wholesale to retail stores) and D2C (own e-comm)
- 18 SKUs across 4 categories: Wallets, Bags, Belts, Accessories
- 12 months of daily transaction-level data (Jul 2025 - Jun 2026)

Deliberate problems baked in (so the dashboard has real insights to surface):
1. MARGIN LEAK: "Classic Bifold Wallet - Tan" has had 3 silent cost increases
   from supplier but retail price was never adjusted -> margin erosion
2. SLOW-MOVING INVENTORY: "Embossed Clutch - Maroon" launched with hype,
   demand collapsed after month 2, now sitting in inventory aging out
3. DEMAND SPIKE / STOCKOUT RISK: "Everyday Tote - Black" has been
   trending up steadily for last 8 weeks (organic, no marketing push)
   and inventory cover is shrinking
4. CHANNEL SHIFT: D2C margin is structurally better than B2B but B2B
   volume dependency is growing, quietly dragging blended margin down
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# -------------------------------------------------------------------
# 1. PRODUCT CATALOG
# -------------------------------------------------------------------
products = [
    # SKU_ID, Name, Category, Base_Cost, Base_Price, Channel_Bias (B2B weight)
    ("WAL-001", "Classic Bifold Wallet - Tan",      "Wallets",     320, 899, 0.55),
    ("WAL-002", "Classic Bifold Wallet - Black",    "Wallets",     320, 899, 0.55),
    ("WAL-003", "Slim Cardholder - Brown",          "Wallets",     180, 549, 0.45),
    ("WAL-004", "Zip Around Wallet - Tan",          "Wallets",     410, 1199, 0.50),
    ("BAG-001", "Everyday Tote - Black",            "Bags",        850, 2499, 0.40),
    ("BAG-002", "Everyday Tote - Tan",               "Bags",        850, 2499, 0.40),
    ("BAG-003", "Embossed Clutch - Maroon",          "Bags",        620, 1899, 0.35),
    ("BAG-004", "Messenger Bag - Brown",             "Bags",       1100, 3299, 0.60),
    ("BAG-005", "Laptop Sleeve - Grey",              "Bags",        540, 1599, 0.50),
    ("BLT-001", "Reversible Belt - Black/Brown",     "Belts",       260, 799, 0.65),
    ("BLT-002", "Formal Belt - Black",               "Belts",       210, 649, 0.65),
    ("BLT-003", "Casual Belt - Tan",                 "Belts",       230, 699, 0.55),
    ("ACC-001", "Keychain - Brown",                  "Accessories",  60, 249, 0.70),
    ("ACC-002", "Passport Cover - Tan",              "Accessories", 140, 449, 0.40),
    ("ACC-003", "Watch Strap - Black",               "Accessories", 190, 599, 0.45),
    ("ACC-004", "Card Sleeve - Maroon",              "Accessories",  90, 299, 0.40),
    ("BAG-006", "Travel Duffel - Olive",             "Bags",       1450, 4299, 0.55),
    ("WAL-005", "Long Wallet - Black",               "Wallets",     380, 1099, 0.50),
]

product_df = pd.DataFrame(products, columns=[
    "sku_id", "product_name", "category", "base_cost", "base_price", "b2b_weight"
])

# -------------------------------------------------------------------
# 2. DATE RANGE (12 months daily)
# -------------------------------------------------------------------
start_date = datetime(2025, 7, 1)
end_date = datetime(2026, 6, 26)
date_range = pd.date_range(start_date, end_date, freq="D")

# Indian festive/seasonal demand multipliers by month
seasonal_multiplier = {
    7: 0.85, 8: 0.90, 9: 1.05, 10: 1.45,  # Oct: Diwali run-up
    11: 1.30, 12: 1.15, 1: 0.80, 2: 0.85,
    3: 0.95, 4: 1.00, 5: 1.05, 6: 1.00
}

records = []

for _, prod in product_df.iterrows():
    sku = prod["sku_id"]
    name = prod["product_name"]
    category = prod["category"]
    base_cost = prod["base_cost"]
    base_price = prod["base_price"]
    b2b_weight = prod["b2b_weight"]

    # Base daily demand (units) - varies by product popularity
    if category == "Bags":
        base_daily_units = np.random.uniform(2.5, 5.5)
    elif category == "Wallets":
        base_daily_units = np.random.uniform(4, 8)
    elif category == "Belts":
        base_daily_units = np.random.uniform(3, 6)
    else:
        base_daily_units = np.random.uniform(5, 10)

    for day_idx, date in enumerate(date_range):
        month = date.month
        weekday = date.weekday()

        seasonal_mult = seasonal_multiplier[month]
        weekend_mult = 1.25 if weekday >= 5 else 1.0
        noise = np.random.normal(1.0, 0.18)

        # --- DELIBERATE PATTERN 1: Margin leak on WAL-001 ---
        cost = base_cost
        price = base_price
        if sku == "WAL-001":
            # 3 silent supplier cost increases, price never moves
            if date >= datetime(2025, 10, 1):
                cost = base_cost * 1.08
            if date >= datetime(2026, 1, 15):
                cost = base_cost * 1.16
            if date >= datetime(2026, 4, 1):
                cost = base_cost * 1.27
            # price stays flat at base_price the whole year (the leak)

        # --- DELIBERATE PATTERN 2: Hype-then-collapse on BAG-003 ---
        demand_mult = 1.0
        if sku == "BAG-003":
            days_since_launch = day_idx
            if days_since_launch < 45:
                demand_mult = 2.4  # launch hype
            elif days_since_launch < 75:
                demand_mult = 1.3  # cooling
            else:
                demand_mult = 0.04  # collapsed and stays dead - severe enough
                                      # to survive festive-season multipliers later

        # --- DELIBERATE PATTERN 3: Organic uptrend on BAG-001 ---
        if sku == "BAG-001":
            weeks_from_end = (end_date - date).days / 7
            if weeks_from_end <= 8:
                # steady climb over last 8 weeks
                ramp = 1.0 + (8 - weeks_from_end) * 0.09
                demand_mult = ramp

        # --- DELIBERATE PATTERN 4: Channel mix shift (gradual B2B growth) ---
        days_total = (end_date - start_date).days
        b2b_drift = b2b_weight + (day_idx / days_total) * 0.12  # B2B share creeps up
        b2b_drift = min(b2b_drift, 0.85)

        expected_units = base_daily_units * seasonal_mult * weekend_mult * noise * demand_mult
        units = max(0, np.random.poisson(max(expected_units, 0.1)))

        if units == 0:
            continue

        # Split units across channels
        b2b_units = np.random.binomial(units, b2b_drift)
        d2c_units = units - b2b_units

        # B2B gets wholesale discount (~35% off retail), D2C is full retail
        b2b_price = price * 0.65
        d2c_price = price * np.random.uniform(0.97, 1.0)  # occasional small discount

        if b2b_units > 0:
            records.append({
                "date": date, "sku_id": sku, "product_name": name, "category": category,
                "channel": "B2B", "units_sold": b2b_units, "unit_cost": round(cost, 2),
                "unit_price": round(b2b_price, 2),
                "revenue": round(b2b_units * b2b_price, 2),
                "cogs": round(b2b_units * cost, 2),
            })
        if d2c_units > 0:
            records.append({
                "date": date, "sku_id": sku, "product_name": name, "category": category,
                "channel": "D2C", "units_sold": d2c_units, "unit_cost": round(cost, 2),
                "unit_price": round(d2c_price, 2),
                "revenue": round(d2c_units * d2c_price, 2),
                "cogs": round(d2c_units * cost, 2),
            })

sales_df = pd.DataFrame(records)
sales_df["gross_margin"] = sales_df["revenue"] - sales_df["cogs"]
sales_df["margin_pct"] = (sales_df["gross_margin"] / sales_df["revenue"] * 100).round(2)

sales_df = sales_df.sort_values("date").reset_index(drop=True)

print(f"Generated {len(sales_df):,} transaction rows")
print(f"Date range: {sales_df['date'].min()} to {sales_df['date'].max()}")
print(f"Total revenue: ₹{sales_df['revenue'].sum():,.0f}")
print(f"Total SKUs: {sales_df['sku_id'].nunique()}")

sales_df.to_csv("/home/claude/dashboard_project/sales_transactions.csv", index=False)
product_df.to_csv("/home/claude/dashboard_project/product_catalog.csv", index=False)

print("\nSaved: sales_transactions.csv, product_catalog.csv")
