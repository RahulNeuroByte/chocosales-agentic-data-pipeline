import numpy as np

def transform(valid):
    products = valid["products"]
    info = products[["product_id", "product_name", "category", "cost_price"]]
    sales = valid["sales"].merge(info, on="product_id").merge(
        valid["retailers"][["retailer_id", "retailer_name", "city", "state", "region"]],
        on="retailer_id")
    sales["gross_amount"] = sales.quantity * sales.unit_price
    sales["discount_amount"] = sales.gross_amount * sales.discount_percentage / 100
    sales["net_amount"] = sales.gross_amount - sales.discount_amount
    sales["total_cost"] = sales.quantity * sales.cost_price
    sales["profit"] = sales.net_amount - sales.total_cost
    sales["profit_margin"] = (sales.profit / sales.net_amount.replace(0, np.nan) * 100).fillna(0).round(2)
    sales["sales_month"] = sales.sales_date.dt.month
    sales["sales_quarter"] = sales.sales_date.dt.quarter
    sales["sales_year"] = sales.sales_date.dt.year

    stock = valid["inventory"].merge(info, on="product_id")
    stock["available_stock"] = stock.opening_stock + stock.received_stock
    stock["closing_stock"] = stock.available_stock - stock.dispatched_stock - stock.damaged_stock
    stock["inventory_value"] = stock.closing_stock * stock.cost_price
    stock["stock_status"] = np.select(
        [stock.closing_stock == 0, stock.closing_stock <= stock.reorder_level],
        ["Out of Stock", "Low Stock"], default="Available")
    return sales, stock
