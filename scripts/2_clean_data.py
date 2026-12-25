"""Clean the raw file, split it into 3 tables and write the MySQL insert script."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data/clean"

df = pd.read_csv(ROOT / "data/raw/sales_raw.csv")
raw_rows = len(df)

# 1. Standardise text
for col in ["customer_name", "city", "product", "category"]:
    df[col] = df[col].str.strip().str.title()

# 2. Standardise dates (three formats in the raw file)
parsed = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"]:
    parsed = parsed.fillna(pd.to_datetime(df["order_date"], format=fmt, errors="coerce"))
df["order_date"] = parsed

# 3. Remove duplicate orders
df = df.drop_duplicates(subset="order_id").sort_values("order_id")
duplicates = raw_rows - len(df)

# 4. Handle missing values
missing = int(df.isna().sum().sum())
for col, key in [("category", "product"), ("unit_price", "product"), ("city", "customer_name")]:
    lookup = df.dropna(subset=[col]).groupby(key)[col].agg(lambda s: s.mode().iloc[0])
    df[col] = df[col].fillna(df[key].map(lookup))
df["city"] = df["city"].fillna("Unknown")
df["quantity"] = df["quantity"].fillna(df["quantity"].median())
df = df.dropna(subset=["order_date", "category", "unit_price"])
df[["quantity", "unit_price"]] = df[["quantity", "unit_price"]].astype(int)
df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")

# 5. Split into related tables
customers = df[["customer_name", "city"]].drop_duplicates("customer_name").sort_values("customer_name")
customers.insert(0, "customer_id", range(1, len(customers) + 1))
products = df[["product", "category", "unit_price"]].drop_duplicates("product").sort_values("product")
products.insert(0, "product_id", range(1, len(products) + 1))
products = products.rename(columns={"product": "product_name"})
orders = df.merge(customers[["customer_id", "customer_name"]], on="customer_name")
orders = orders.merge(products[["product_id", "product_name"]], left_on="product", right_on="product_name")
orders = orders[["order_id", "order_date", "customer_id", "product_id", "quantity"]].sort_values("order_id")

df.assign(revenue=df["quantity"] * df["unit_price"]).to_csv(CLEAN / "sales_clean.csv", index=False)
for name, table in [("customers", customers), ("products", products), ("orders", orders)]:
    table.to_csv(CLEAN / f"{name}.csv", index=False)

def sql_value(v):
    return "'" + v.replace("'", "''") + "'" if isinstance(v, str) else str(v)

with open(ROOT / "sql/02_insert_data.sql", "w") as f:
    f.write("USE sales_db;\n")
    for name, table in [("customers", customers), ("products", products), ("orders", orders)]:
        values = ",\n".join("(" + ", ".join(sql_value(v) for v in row) + ")"
                            for row in table.itertuples(index=False, name=None))
        f.write(f"\nINSERT INTO {name} ({', '.join(table.columns)}) VALUES\n{values};\n")

print(f"Raw rows: {raw_rows} | duplicates removed: {duplicates} | "
      f"missing values handled: {missing} | clean rows: {len(df)}")
