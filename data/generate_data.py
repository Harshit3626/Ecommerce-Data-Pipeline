import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_ecommerce_data(n_records=10000, seed=42):
    """Generate realistic synthetic e-commerce sales data."""
    np.random.seed(seed)

    categories = ["Electronics", "Clothing", "Books", "Home & Kitchen",
                  "Sports", "Beauty", "Toys", "Automotive"]
    regions     = ["North", "South", "East", "West", "Central"]
    statuses    = ["Delivered", "Shipped", "Processing", "Cancelled", "Returned"]
    status_w    = [0.60, 0.15, 0.10, 0.10, 0.05]
    payment     = ["Credit Card", "Debit Card", "UPI", "Net Banking", "COD"]

    start = datetime(2023, 1, 1)
    dates = [start + timedelta(days=int(x)) for x in np.random.randint(0, 730, n_records)]

    category_col = np.random.choice(categories, n_records)

    price_ranges = {
        "Electronics": (5000, 80000), "Clothing": (300, 5000),
        "Books": (100, 1500),         "Home & Kitchen": (500, 15000),
        "Sports": (500, 20000),       "Beauty": (200, 3000),
        "Toys": (300, 8000),          "Automotive": (500, 25000),
    }

    prices      = np.array([np.random.randint(*price_ranges[c]) for c in category_col], dtype=float)
    quantities  = np.random.randint(1, 6, n_records)
    discounts   = np.round(np.random.choice([0, 5, 10, 15, 20, 25, 30], n_records) / 100, 2)
    revenue     = np.round(prices * quantities * (1 - discounts), 2)

    # Inject some nulls & dirty data for ETL realism
    null_idx = np.random.choice(n_records, int(n_records * 0.03), replace=False)
    prices[null_idx] = np.nan

    df = pd.DataFrame({
        "order_id":       [f"ORD{str(i).zfill(6)}" for i in range(1, n_records + 1)],
        "customer_id":    [f"CUST{str(np.random.randint(1, 2001)).zfill(4)}" for _ in range(n_records)],
        "order_date":     dates,
        "category":       category_col,
        "product_name":   [f"{c} Product {np.random.randint(1, 51)}" for c in category_col],
        "unit_price":     prices,
        "quantity":       quantities,
        "discount":       discounts,
        "revenue":        revenue,
        "region":         np.random.choice(regions, n_records),
        "order_status":   np.random.choice(statuses, n_records, p=status_w),
        "payment_method": np.random.choice(payment, n_records),
        "customer_age":   np.random.randint(18, 70, n_records),
        "rating":         np.round(np.random.uniform(1, 5, n_records), 1),
    })

    os.makedirs("data", exist_ok=True)
    df.to_csv("data/raw_ecommerce.csv", index=False)
    print(f"✅ Generated {len(df)} records → data/raw_ecommerce.csv")
    print(f"   Nulls injected: {df['unit_price'].isna().sum()} rows")
    return df


if __name__ == "__main__":
    generate_ecommerce_data()
