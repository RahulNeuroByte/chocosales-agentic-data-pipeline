import os, logging
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
RAW = ROOT / "data" / "raw"
OUT = ROOT / "output"
DIRS = {n: OUT / n for n in ["cleaned", "rejected", "reports", "visuals", "logs"]}
for d in DIRS.values():
    d.mkdir(parents=True, exist_ok=True)

FILES = ["products", "retailers", "sales", "inventory"]
KEYS = {"products": "product_id", "retailers": "retailer_id",
        "sales": "sales_id", "inventory": "inventory_id"}
DB = {k: os.getenv(f"DB_{k.upper()}") for k in ["host", "port", "user", "password", "name"]}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(),
                              logging.FileHandler(DIRS["logs"] / "etl.log")])
log = logging.getLogger("etl")
