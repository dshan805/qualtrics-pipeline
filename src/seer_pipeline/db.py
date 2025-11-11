from typing import Dict
import pandas as pd
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import URL
from contextlib import contextmanager
from .logging_utils import get_logger

log = get_logger(__name__)

# ---------------------------------------------------------------------
# ⚙️  Connection Helpers
# ---------------------------------------------------------------------
def oracle_url(username: str, password: str, host: str, port: str, service_name: str) -> str:
    """🔗 Build an Oracle SQLAlchemy URL"""
    return URL.create(
        drivername="oracle+oracledb",
        username=username,
        password=password,
        host=host,
        port=int(port),
        query={"service_name": service_name},
    )


@contextmanager
def engine_ctx(url: str | URL):
    """🧩 Context manager for SQLAlchemy engine with auto-dispose"""
    eng = create_engine(url, pool_pre_ping=True, future=True)
    try:
        yield eng
    finally:
        eng.dispose()


# ---------------------------------------------------------------------
# 🧾 Simple append/replace upload (no upsert logic)
# ---------------------------------------------------------------------
def upload_dataframe_batch(
    df: pd.DataFrame,
    table_name: str,
    db_url: str,
    if_exists: str = "append",
    batch_size: int = 5000,
) -> None:
    table = table_name.upper()

    # 🧹 Normalize column names & clean string values
    df2 = df.copy()
    df2.columns = [c.upper() for c in df2.columns]
    for c in df2.columns:
        if pd.api.types.is_object_dtype(df2[c]):
            df2[c] = df2[c].astype(str).str.strip()
            df2.loc[df2[c].isin(["", "NONE", "NAN", "NULL"]), c] = None

    # 🔍 Drop duplicates for SURVEY_DATA based on unique key
    if table == "SURVEY_DATA" and {"EXTERNALREFERENCE", "Q_SUBID"}.issubset(df2.columns):
        before = len(df2)
        df2 = df2.drop_duplicates(subset=["EXTERNALREFERENCE", "Q_SUBID"], keep="last")
        after = len(df2)
        if before != after:
            log.warning(
                "⚠️ Dropped %s duplicate rows in SURVEY_DATA (kept last).", before - after
            )

    if df2.empty:
        log.info("ℹ️ No data to upload for table %s", table)
        return

    # 🧮 Fix Oracle FLOAT precision issue
    for col in df2.select_dtypes(include=["float64", "float32"]).columns:
        df2[col] = df2[col].astype(object)

    # 🚀 Begin upload
    with engine_ctx(db_url) as eng:
        with eng.begin() as conn:
            if if_exists == "replace":
                log.info(
                    "🔄 Uploading %s rows to %s using if_exists=replace", len(df2), table
                )

                # 🧱 Try truncate, fallback to delete
                try:
                    conn.execute(text(f"TRUNCATE TABLE {table}"))
                    log.info("🗑️ Truncated existing table %s.", table)
                except Exception as e:
                    log.warning(f"⚠️ Could not truncate {table}: {e}. Attempting manual delete...")
                    try:
                        conn.execute(text(f"DELETE FROM {table}"))
                        log.info("🧹 Deleted all rows from %s.", table)
                    except Exception as e2:
                        log.error(f"🚨 Failed to clear %s: %s", table, e2)

                # 📤 Upload to Oracle
                df2.to_sql(table.lower(), conn, if_exists="append", index=False, chunksize=batch_size)
                log.info("✅ Upload complete for table %s.", table)
                return

            # ➕ Append mode
            log.info("📥 Uploading %s rows to %s using if_exists=append", len(df2), table)
            try:
                insp = inspect(conn)
                if insp.has_table(table):
                    db_cols = [col["name"].upper() for col in insp.get_columns(table)]
                    df2 = df2[[c for c in df2.columns if c in db_cols]] or df2
            except Exception:
                pass

            # 📤 Final write
            df2.to_sql(table.lower(), conn, if_exists="append", index=False, chunksize=batch_size)
            log.info("✅ Successfully appended data to %s.", table)
