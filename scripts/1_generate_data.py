"""Create a sample (synthetic) retail sales file with deliberate quality problems."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)

products = [("Laptop", "Electronics", 45000), ("Smartphone", "Electronics", 18000),
            ("Headphones", "Electronics", 1500), ("Keyboard", "Accessories", 900),
            ("Mouse", "Accessories", 500), ("Backpack", "Accessories", 1200),
            ("Office Chair", "Furniture", 6500), ("Study Table", "Furniture", 5200),
            ("Notebook Pack", "Stationery", 250), ("Pen Set", "Stationery", 150)]
names = ["Aarav", "Diya", "Rohan", "Sneha", "Vivaan", "Isha", "Aditya", "Priya", "Kabir", "Neha"]
surnames = ["Patil", "Sharma", "Joshi", "Kulkarni", "Deshmukh", "Mehta"]
cities = ["Pune", "Mumbai", "Nashik", "Nagpur", "Solapur"]
customers = [(f"{n} {s}", str(rng.choice(cities))) for n in names for s in surnames]
weights = np.array([3, 6, 12, 10, 14, 9, 6, 5, 18, 17], dtype=float)
dates = pd.date_range("2025-01-01", "2025-12-31")
formats = ["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"]

rows = []
for i in range(1, 1201):
    name, city = customers[rng.integers(len(customers))]
    product, category, price = products[rng.choice(len(products), p=weights / weights.sum())]
    date = dates[rng.integers(len(dates))]
    rows.append({"order_id": f"ORD{i:05d}", "order_date": date.strftime(str(rng.choice(formats))),
                 "customer_name": name, "city": city, "product": product,
                 "category": category, "quantity": int(rng.integers(1, 6)), "unit_price": price})
df = pd.DataFrame(rows).astype(object)

def pick(n):
    return rng.choice(len(df), n, replace=False)

for i in pick(80):
    df.at[i, "customer_name"] = "  " + df.at[i, "customer_name"].upper() + " "
for i in pick(70):
    df.at[i, "product"] = df.at[i, "product"].lower() + " "
for col, n in [("city", 40), ("quantity", 30), ("unit_price", 25), ("category", 20)]:
    for i in pick(n):
        df.at[i, col] = None
df = pd.concat([df, df.iloc[pick(45)]]).sample(frac=1, random_state=42)
df.to_csv(ROOT / "data/raw/sales_raw.csv", index=False)
print(f"Raw file created: {len(df)} rows")
