import pandas as pd
from .config import RAW, FILES, log

def extract():
    data = {}
    for name in FILES:
        path = RAW / f"{name}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Missing source file: {path}")
        # read everything as text so rejected rows keep their original values
        data[name] = pd.read_csv(path, dtype=str)
        log.info("Extracted %s: %s rows", name, len(data[name]))
    return data
