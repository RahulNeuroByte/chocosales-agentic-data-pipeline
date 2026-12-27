import pandas as pd
from .config import DIRS, log

def explore(data):
    rows = []
    for name, df in data.items():
        log.info("%s shape=%s\n%s", name, df.shape, df.head().to_string())
        df.describe().to_csv(DIRS["reports"] / f"describe_{name}.csv")
        rows.append({"dataset": name, "total_records": len(df),
                     "missing_values": int(df.isnull().sum().sum()),
                     "duplicate_records": int(df.duplicated().sum())})
    pd.DataFrame(rows).to_csv(DIRS["reports"] / "data_exploration_report.csv", index=False)
