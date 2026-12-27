import numpy as np
import pandas as pd

NUMBERS = ["weight_grams", "cost_price", "selling_price", "quantity", "unit_price",
           "discount_percentage", "opening_stock", "received_stock",
           "dispatched_stock", "damaged_stock", "reorder_level"]
DATES = ["registration_date", "sales_date", "last_updated"]
TITLE = ["product_name", "category", "city", "state", "region", "status",
         "retailer_type", "payment_status", "warehouse_city", "manufacturing_location"]

def clean(df):
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()
    for col in df.columns:
        df[col] = df[col].str.strip().replace("", np.nan)
    for col in df.columns.intersection(TITLE):
        df[col] = df[col].str.title()
    for col in df.columns[df.columns.str.endswith("_id")]:
        df[col] = df[col].str.upper()
    if "payment_mode" in df:
        df["payment_mode"] = df["payment_mode"].str.title().replace({"Upi": "UPI"})
    for col in df.columns.intersection(NUMBERS):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in df.columns.intersection(DATES):
        df[col] = pd.to_datetime(df[col], format="%Y-%m-%d", errors="coerce")
    if "manufacturing_location" in df:
        df["manufacturing_location"] = df["manufacturing_location"].fillna("Unknown")
    return df
