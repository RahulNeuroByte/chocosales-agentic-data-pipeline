import re
import pandas as pd
from sqlalchemy import create_engine, inspect, text
from ..config import DB
from ..load import server_url

def engine():
    return create_engine(server_url(DB["name"]))

def schema():
    info = inspect(engine())
    return "\n".join(f"{t}({', '.join(c['name'] for c in info.get_columns(t))})"
                     for t in info.get_table_names())

def check_sql(sql):
    sql = sql.strip().strip("`").removeprefix("sql").strip().rstrip(";")
    blocked = r"\b(insert|update|delete|drop|alter|create|truncate|grant|outfile|dumpfile|load_file|sleep|benchmark)\b"
    if not sql.lower().startswith("select") or ";" in sql or re.search(blocked, sql, re.I):
        raise ValueError("Only a single read-only SELECT is allowed")
    return sql

def run_query(sql):
    with engine().connect() as con:
        con.execute(text("SET SESSION TRANSACTION READ ONLY"))
        return pd.read_sql(text(check_sql(sql).replace(":", r"\:")), con).head(200)
