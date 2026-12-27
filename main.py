import sys
from datetime import datetime
import pandas as pd
from src.config import DIRS, log
from src.extract import extract
from src.explore import explore
from src.clean import clean
from src.validate import validate
from src.transform import transform
from src.analytics import analytics

def run(load_db=True):
    batch_id = datetime.now().strftime("%Y%m%d%H%M%S")
    data = extract()
    explore(data)
    valid, rejected, summary = {}, {}, []
    for name, raw in data.items():  # order matters: masters before sales and inventory
        valid[name], rejected[name] = validate(name, raw, clean(raw), valid, batch_id)
        valid[name].to_csv(DIRS["cleaned"] / f"{name}.csv", index=False)
        rejected[name].to_csv(DIRS["rejected"] / f"rejected_{name}.csv", index=False)
        summary.append({"batch_id": batch_id, "dataset": name, "total": len(raw),
                        "valid": len(valid[name]), "rejected": len(rejected[name])})
    sales, stock = transform(valid)
    analytics(data, valid, sales, stock, rejected)

    info = ["source_file", "source_row_number", "record_id", "rejection_reason", "rejected_at", "batch_id"]
    tables = {**valid, "consolidated_sales": sales, "consolidated_inventory": stock,
              **{f"rejected_{n}": df for n, df in rejected.items()},
              "consolidated_rejected_records": pd.concat([df[info] for df in rejected.values()]),
              "etl_execution_summary": pd.DataFrame(summary)}
    for name in ["consolidated_sales", "consolidated_inventory"]:
        tables[name].to_csv(DIRS["cleaned"] / f"{name}.csv", index=False)
    tables["consolidated_rejected_records"].to_csv(DIRS["rejected"] / "all_rejected.csv", index=False)
    log.info("Summary\n%s", pd.DataFrame(summary).to_string(index=False))
    if load_db:
        from src.load import load
        load(tables)

if __name__ == "__main__":
    run(load_db="--no-db" not in sys.argv)
