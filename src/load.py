'''
from sqlalchemy import create_engine, text, String
from sqlalchemy.engine import URL
from .config import DB, KEYS, log

def server_url(database=None):
    return URL.create("mysql+pymysql", username=DB["user"], password=DB["password"],
                      host=DB["host"], port=int(DB["port"]), database=database)

def load(tables):
    with create_engine(server_url()).begin() as con:
        con.execute(text(f"CREATE DATABASE IF NOT EXISTS `{DB['name']}`"))
    engine = create_engine(server_url(DB["name"]))
    with engine.begin() as con:
        # full refresh, so running twice never duplicates rows
        #con.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for name, df in tables.items():
            types = {c: String(20) for c in df.columns if c.endswith("_id")}
            df.to_sql(name, con, if_exists="replace", index=False, dtype=types)
            log.info("Loaded %s: %s rows", name, len(df))
        for name, key in KEYS.items():
            con.execute(text(f"ALTER TABLE {name} ADD PRIMARY KEY ({key})"))
        for child, col, parent in [("sales", "product_id", "products"),
                                   ("sales", "retailer_id", "retailers"),
                                   ("inventory", "product_id", "products")]:
            con.execute(text(f"ALTER TABLE {child} ADD FOREIGN KEY ({col}) REFERENCES {parent}({col})"))
        con.execute(text("SET FOREIGN_KEY_CHECKS=1"))
'''

from sqlalchemy import create_engine, text, String
from sqlalchemy.engine import URL
from .config import DB, KEYS, log
 
# child column -> parent table
FOREIGN_KEYS = [("sales", "product_id", "products"),
                ("sales", "retailer_id", "retailers"),
                ("inventory", "product_id", "products")]
 
 
def server_url(database=None):
    return URL.create("mysql+pymysql", username=DB["user"],
                      password=DB["password"], host=DB["host"],
                      port=int(DB["port"]), database=database)
 
 
def load(tables):
    # create the database if it is not there
    with create_engine(server_url()).begin() as con:
        con.execute(text(f"CREATE DATABASE IF NOT EXISTS `{DB['name']}`"))
 
    engine = create_engine(server_url(DB["name"]))
    with engine.begin() as con:
        con.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        # drop old tables first, so old foreign keys cannot block the reload
        con.execute(text(f"DROP TABLE IF EXISTS {', '.join(tables)}"))
 
        for name, df in tables.items():
            types = {c: String(20) for c in df.columns if c.endswith("_id")}
            df.to_sql(name, con, if_exists="replace", index=False, dtype=types)
            log.info("Loaded %s: %s rows", name, len(df))
 
        for name, key in KEYS.items():
            con.execute(text(f"ALTER TABLE {name} ADD PRIMARY KEY ({key})"))
 
        con.execute(text("SET FOREIGN_KEY_CHECKS=1"))
        for child, column, parent in FOREIGN_KEYS:
            con.execute(text(f"ALTER TABLE {child} ADD FOREIGN KEY ({column}) "
                             f"REFERENCES {parent}({column})"))