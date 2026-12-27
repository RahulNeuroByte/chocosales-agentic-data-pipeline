import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from .config import DIRS

def analytics(data, valid, sales, stock, rejected):
    def total(col):
        return sales.groupby(col)[["net_amount", "profit", "quantity"]].sum().sort_values("net_amount", ascending=False)

    kpis = {"transactions": len(sales), "quantity": sales.quantity.sum(),
            "gross_revenue": sales.gross_amount.sum(), "net_revenue": sales.net_amount.sum(),
            "discount": sales.discount_amount.sum(), "profit": sales.profit.sum(),
            "avg_transaction": sales.net_amount.mean(),
            "pending_amount": sales.loc[sales.payment_status == "Pending", "net_amount"].sum()}
    product = total("product_name")
    reports = {
        "kpis": pd.Series(kpis, name="value").round(2),
        "top5_products": product.nlargest(5, "net_amount"),
        "bottom5_products": product.nsmallest(5, "net_amount"),
        "product_profit": product,
        "top5_retailers": total(["retailer_id", "retailer_name"]).head(5),
        "monthly": total(["sales_year", "sales_month"]).sort_index(),
        "quarterly": total(["sales_year", "sales_quarter"]).sort_index(),
        "payment_modes": sales.payment_mode.value_counts(),
        "region_category_pivot": sales.pivot_table(index="region", columns="category", values="net_amount", aggfunc="sum", fill_value=0),
        "products_no_sales": valid["products"][~valid["products"].product_id.isin(sales.product_id)],
        "retailers_no_sales": valid["retailers"][~valid["retailers"].retailer_id.isin(sales.retailer_id)],
        "unmatched_product_inventory": valid["products"][["product_id"]].merge(valid["inventory"][["product_id"]], how="outer", indicator=True).query("_merge != 'both'"),
        "low_and_out_of_stock": stock[stock.stock_status != "Available"],
        "warehouse_value": stock.groupby("warehouse_name").inventory_value.sum(),
        "rejection_pct": pd.Series({n: round(len(rejected[n]) / len(data[n]) * 100, 2) for n in data}, name="rejected_pct"),
    }
    for col in ["category", "city", "state", "region"]:
        reports[f"by_{col}"] = total(col)
    for name, result in reports.items():
        result.to_csv(DIRS["reports"] / f"{name}.csv")

    charts = {"top_products": (reports["top5_products"].net_amount, "bar"),
              "region_revenue": (reports["by_region"].net_amount, "bar"),
              "monthly_trend": (reports["monthly"].net_amount, "line"),
              "rejection_pct": (reports["rejection_pct"], "bar")}
    for name, (series, kind) in charts.items():
        ax = series.plot(kind=kind, title=name.replace("_", " ").title(), figsize=(9, 5))
        ax.figure.tight_layout()
        ax.figure.savefig(DIRS["visuals"] / f"{name}.png")
        plt.close(ax.figure)
