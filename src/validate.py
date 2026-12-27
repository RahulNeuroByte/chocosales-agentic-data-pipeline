from datetime import datetime
import pandas as pd
from .config import KEYS

def rules(name, df, valid):
    """Return {reason: boolean mask of bad rows}."""
    key = KEYS[name]
    prefix = {"products": "P", "retailers": "R", "sales": "S", "inventory": "I"}[name]
    bad = {"Invalid ID format": ~df[key].fillna("").str.fullmatch(prefix + r"\d{3,}"),
           "Duplicate ID": df[key].duplicated()}
    if name == "products":
        bad["Missing product name"] = df.product_name.isna()
        bad["Missing category"] = df.category.isna()
        bad["Invalid weight"] = ~(df.weight_grams > 0)
        bad["Invalid cost price"] = ~(df.cost_price > 0)
        bad["Selling price below cost or missing"] = ~(df.selling_price >= df.cost_price)
        bad["Invalid status"] = ~df.status.isin(["Active", "Inactive"])
    elif name == "retailers":
        bad["Missing retailer name"] = df.retailer_name.isna()
        bad["Invalid contact number"] = ~df.contact_number.fillna("").str.fullmatch(r"\d{10}")
        bad["Invalid region"] = ~df.region.isin(["North", "South", "East", "West"])
        bad["Invalid registration date"] = df.registration_date.isna()
        bad["Missing city or state"] = df.city.isna() | df.state.isna()
    else:
        bad["Product ID not in valid products"] = ~df.product_id.isin(valid["products"].product_id)
    if name == "sales":
        bad["Retailer ID not in valid retailers"] = ~df.retailer_id.isin(valid["retailers"].retailer_id)
        bad["Invalid quantity"] = ~(df.quantity > 0)
        bad["Invalid unit price"] = ~(df.unit_price > 0)
        bad["Invalid discount"] = ~df.discount_percentage.between(0, 100)
        bad["Invalid date"] = df.sales_date.isna()
        bad["Future date"] = df.sales_date > datetime.now()
        bad["Invalid payment mode"] = ~df.payment_mode.isin(["Cash", "UPI", "Card", "Credit"])
        bad["Invalid payment status"] = ~df.payment_status.isin(["Paid", "Pending"])
    if name == "inventory":
        stock = df[["opening_stock", "received_stock", "dispatched_stock", "damaged_stock"]]
        bad["Negative or missing stock"] = ~(stock >= 0).all(axis=1)
        bad["Missing warehouse name"] = df.warehouse_name.isna()
        bad["Invalid reorder level"] = ~(df.reorder_level > 0)
        bad["Invalid date"] = df.last_updated.isna()
        bad["Insufficient available stock"] = (df.dispatched_stock + df.damaged_stock
                                               > df.opening_stock + df.received_stock)
    return bad

def validate(name, raw, df, valid, batch_id):
    bad = pd.DataFrame(rules(name, df, valid))
    is_bad = bad.any(axis=1)
    rejected = raw[is_bad].copy()
    rejected["source_file"] = f"{name}.csv"
    rejected["source_row_number"] = rejected.index + 2
    rejected["record_id"] = rejected[KEYS[name]]
    rejected["rejection_reason"] = ["; ".join(bad.columns[row]) for row in bad[is_bad].to_numpy()]
    rejected["rejected_at"] = datetime.now()
    rejected["batch_id"] = batch_id
    return df[~is_bad].copy(), rejected
