"""
manage_db.py
CLI for initializing Oracle schema objects (tables + FKs) in the CURRENT USER's schema.

Usage:
  # Create tables + FKs
  python db/manage_db.py init

  # Create tables only
  python db/manage_db.py create-tables

  # Add foreign keys only
  python db/manage_db.py add-fks
"""

import argparse
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL

# Load environment variables
load_dotenv()

# Treat ORACLE_SID as SERVICE_NAME (XE 21c+ default: XEPDB1)
ORACLE_USERNAME = os.getenv("ORACLE_USERNAME", "")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD", "")
ORACLE_HOST     = os.getenv("ORACLE_HOST", "localhost")
ORACLE_PORT     = int(os.getenv("ORACLE_PORT", "1521"))
ORACLE_SERVICE  = os.getenv("ORACLE_SID", "XEPDB1")

def build_engine(user: str, pwd: str, host: str, port: int, service: str) -> Engine:
    """
    Build an Engine using SQLAlchemy's URL.create (avoids URL-encoding issues with passwords).
    """
    if not user or not pwd:
        raise SystemExit("❌ Missing ORACLE_USERNAME/ORACLE_PASSWORD in .env")

    url = URL.create(
        "oracle+oracledb",
        username=user,
        password=pwd,
        host=host,
        port=port,
        query={"service_name": service},
    )
    return create_engine(url, future=True)

def split_sql_statements(sql_text: str):
    """
    Split script on lines that contain only "/" (keeps semicolons inside PL/SQL).
    Each returned item should be a complete SQL/PLSQL statement or block.
    """
    text_norm = sql_text.replace("\r\n", "\n").replace("\r", "\n")
    parts = re.split(r"^\s*/\s*$", text_norm, flags=re.MULTILINE)
    return [p.strip() for p in parts if p.strip()]

def run_sql_file(engine: Engine, path: Path):
    sql = path.read_text(encoding="utf-8")
    stmts = split_sql_statements(sql)
    with engine.begin() as conn:
        for stmt in stmts:
            conn.execute(text(stmt))
    print(f"✅ Executed {path.name} ({len(stmts)} statements)")

def main():
    parser = argparse.ArgumentParser(description="Manage Oracle schema setup (current user only)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Create tables + add FKs")
    sub.add_parser("create-tables", help="Create tables only")
    sub.add_parser("add-fks", help="Add foreign keys only")
    args = parser.parse_args()

    engine = build_engine(ORACLE_USERNAME, ORACLE_PASSWORD, ORACLE_HOST, ORACLE_PORT, ORACLE_SERVICE)

    schema_path = Path(__file__).resolve().parent / "schema"
    sql_tables = schema_path / "02_create_tables.sql"
    sql_fks    = schema_path / "03_add_foreign_keys.sql"

    if args.command == "init":
        if sql_tables.exists():
            run_sql_file(engine, sql_tables)
        else:
            print("⚠️  02_create_tables.sql not found")
        if sql_fks.exists():
            run_sql_file(engine, sql_fks)
        else:
            print("ℹ️  03_add_foreign_keys.sql not found")

    elif args.command == "create-tables":
        if sql_tables.exists():
            run_sql_file(engine, sql_tables)
        else:
            print("⚠️  02_create_tables.sql not found")

    elif args.command == "add-fks":
        if sql_fks.exists():
            run_sql_file(engine, sql_fks)
        else:
            print("⚠️  03_add_foreign_keys.sql not found")

    print("🎯 Done.")

if __name__ == "__main__":
    main()
