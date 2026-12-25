"""Run the MySQL project queries in SQLite, without a MySQL server."""
import re
import sqlite3
from pathlib import Path

SQL = Path(__file__).resolve().parents[1] / "sql"

def read(name):
    text = (SQL / name).read_text()
    return re.sub(r"(DROP DATABASE|CREATE DATABASE|USE )[^;]*;", "", text)

db = sqlite3.connect(":memory:")
db.create_function("DATE_FORMAT", 2, lambda date, fmt: date[:7])
db.executescript(read("01_create_tables.sql"))
db.executescript(read("02_insert_data.sql"))

number = 0
for query in read("03_analysis_queries.sql").split(";"):
    if "SELECT" in query:
        number += 1
        print(f"\n--- Query {number} ---")
        for row in db.execute(query).fetchmany(10):
            print(row)