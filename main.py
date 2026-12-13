import re
import shutil
import sqlite3
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel

from llm import to_sql

BASE = Path(__file__).resolve().parent
DB = BASE / "college.db"
BACKUP = BASE / "college.bak"
app = FastAPI()

WRITE_WORDS = {"insert", "update", "delete", "create", "alter", "drop"}
NAME = r'(?:\w+\.)?["`\[]?(\w+)'
CHANGE_RE = [re.compile(p, re.I) for p in (
    r"^insert\s+(?:or\s+\w+\s+)?into\s+" + NAME,
    r"^update\s+(?:or\s+\w+\s+)?" + NAME,
    r"^delete\s+from\s+" + NAME,
    r"^create\s+(?:temp\w*\s+)?table\s+(?:if\s+not\s+exists\s+)?" + NAME,
    r"^alter\s+table\s+" + NAME,
)]
RENAME_RE = re.compile(r"\brename\s+to\s+[\"`\[]?(\w+)", re.I)
last_changed = None  # the only table that can be downloaded
BLOCKED = re.compile(r"\b(attach|detach|pragma|vacuum|load_extension)\b", re.I)


class Sql(BaseModel):
    sql: str


def connect():
    # Read-only: used for SELECT questions and for reading the schema
    db = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def kind_of(sql):
    """'read' for one SELECT, 'write' for one data/structure change, else None."""
    s = sql.strip().rstrip(";").strip()
    if not s or ";" in s or BLOCKED.search(s):
        return None
    word = s.split(None, 1)[0].lower()
    if word == "select":
        return "read"
    return "write" if word in WRITE_WORDS else None


def changed_table(sql):
    """Name of the table a write statement touched (None for DROP, indexes, views)."""
    s = sql.strip()
    for rx in CHANGE_RE:
        m = rx.match(s)
        if m:
            rename = RENAME_RE.search(s)
            return rename.group(1) if rename else m.group(1)
    return None


def backup():
    if DB.exists():
        shutil.copy(DB, BACKUP)


def clean(name):
    return re.sub(r"\W+", "_", name.strip().lower()).strip("_") or "col"


def table_names(db):
    return [r[0] for r in db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]


@app.get("/")
def home():
    return FileResponse(BASE / "index.html")


@app.post("/upload")
def upload(file: UploadFile):
    try:
        df = pd.read_csv(file.file)  # CSV -> DataFrame
        df.columns = [clean(str(c)) for c in df.columns]
        table = "csv_" + clean(Path(file.filename).stem)
        backup()
        db = sqlite3.connect(DB)
        try:
            df.to_sql(table, db, if_exists="replace", index=False)  # DataFrame -> SQLite
        finally:
            db.close()
    except Exception as e:
        raise HTTPException(400, f"Could not load CSV: {e}")
    return {"table": table, "row_count": len(df), "columns": list(df.columns)}


@app.get("/ask")
def ask(question: str):
    db = connect()
    try:
        schema = "\n".join(r["sql"] for r in db.execute(
            "SELECT sql FROM sqlite_master WHERE type='table'"))
        try:
            sql = to_sql(question, schema)
        except Exception as e:
            raise HTTPException(502, f"LLM request failed: {e}")
        kind = kind_of(sql)
        if kind is None:
            raise HTTPException(400, f"Statement not allowed: {sql}")
        if kind == "write":  # never run changes without the user's confirmation
            return {"sql": sql, "kind": "write"}
        try:
            rows = [dict(r) for r in db.execute(sql).fetchmany(100)]
        except sqlite3.Error as e:
            raise HTTPException(400, f"Query failed: {e}")
        return {"sql": sql, "kind": "read", "rows": rows}
    finally:
        db.close()


@app.post("/run")
def run(body: Sql):
    # Called after the user clicks Confirm. The SQL is checked again here.
    if kind_of(body.sql) != "write":
        raise HTTPException(400, "Only one INSERT, UPDATE, DELETE, CREATE, ALTER or DROP is allowed")
    backup()
    db = sqlite3.connect(DB)
    try:
        cur = db.execute(body.sql)
        db.commit()
        global last_changed
        name = changed_table(body.sql)
        last_changed = name if name in table_names(db) else None
        return {"changed": max(cur.rowcount, 0), "table": last_changed}
    except sqlite3.Error as e:
        raise HTTPException(400, f"Change failed: {e}")
    finally:
        db.close()


@app.post("/undo")
def undo():
    if not BACKUP.exists():
        raise HTTPException(400, "Nothing to undo")
    global last_changed
    shutil.copy(BACKUP, DB)
    BACKUP.unlink()
    last_changed = None
    return {"ok": True}


@app.get("/download/{table}")
def download(table: str):
    db = connect()
    try:
        if table != last_changed or table not in table_names(db):
            raise HTTPException(404, "Only the table you just changed can be downloaded")
        safe = table.replace('"', '""')
        df = pd.read_sql_query(f'SELECT * FROM "{safe}"', db)
    finally:
        db.close()
    return Response(df.to_csv(index=False), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{table}.csv"'})
