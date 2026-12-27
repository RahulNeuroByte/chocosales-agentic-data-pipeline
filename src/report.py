import pandas as pd
from .config import DIRS
 
def load_frames():
    sales = pd.read_csv(DIRS["cleaned"] / "consolidated_sales.csv", parse_dates=["sales_date"])
    stock = pd.read_csv(DIRS["cleaned"] / "consolidated_inventory.csv")
    bad = pd.read_csv(DIRS["rejected"] / "all_rejected.csv")
    return sales, stock, bad
 
def top(sales, column, count=10):
    return sales.groupby(column).net_amount.sum().nlargest(count).round(2)
 
def html_report(sales, stock, bad):
    kpis = pd.DataFrame({"Value": [f"{sales.net_amount.sum():,.0f}", f"{sales.profit.sum():,.0f}",
                                   f"{len(sales):,}", f"{len(bad):,}"]},
                        index=["Net revenue (INR)", "Profit (INR)", "Transactions", "Rejected records"])
    sections = {"Key figures": kpis,
                "Top products": top(sales, "product_name").to_frame(),
                "Revenue by region": top(sales, "region").to_frame(),
                "Stock needing attention": stock[stock.stock_status != "Available"][
                    ["product_name", "warehouse_name", "closing_stock", "stock_status"]],
                "Rejection reasons": bad.rejection_reason.value_counts().to_frame()}
    style = ("<style>body{font-family:Segoe UI;margin:40px;color:#2d1b4e}table{border-collapse:collapse}"
             "td,th{border:1px solid #ddd;padding:6px 12px}</style>")
    return "<meta charset='utf-8'>" + style + "<h1>Sales Performance Report</h1>" + "".join(
        f"<h2>{title}</h2>{table.to_html()}" for title, table in sections.items())