from typing import Optional
import os
import pandas as pd
from .transforms import fill_missing_externalrefs

from .config import get_configs
from .qualtrics import QualtricsClient
from .transforms import pivot_survey_data, remove_html_tags_from_column
from .io_utils import make_timestamped_dir, write_csvs
from .db import oracle_url, upload_dataframe_batch
from .logging_utils import get_logger

log = get_logger(__name__)


# ---------------------------------------------------------------------
# 📥 Pull Qualtrics Data → Transform → Write to CSVs
# ---------------------------------------------------------------------
def pull_all(
    survey_name: Optional[str] = None,
    survey_id: Optional[str] = None,
    end_date: str = "",
    outdir: Optional[str] = None,
) -> str:
    """
    Main entrypoint for pulling Qualtrics survey data and building all helper tables.
    Produces timestamped CSV outputs under the given outdir.
    """
    qcfg, _, appcfg = get_configs()
    cli = QualtricsClient(api_token=qcfg.api_token, data_center=qcfg.data_center)

    if not survey_id and not survey_name:
        raise ValueError("Provide either survey_id or survey_name.")

    if not survey_id:
        survey_id = cli.get_survey_id_by_name(survey_name)

    # 🔹 Step 1: Pull main Qualtrics datasets
    log.info("📡 Pulling main Qualtrics datasets...")
    survey_df = cli.get_survey_data_raw(survey_id)
    meta_df = cli.get_meta_data(survey_id)
    _ = cli.get_survey_questions_json(survey_id)
    email_df = cli.list_distributions(survey_id)
    survey_info_df = cli.get_survey_info(survey_id, end_date=end_date)

    # 🔹 Step 2: Ensure ExternalReference completeness
    log.info("🔍 Checking EXTERNALREFERENCE completeness...")
    survey_df = fill_missing_externalrefs(survey_df, survey_id)
    log.info("✅ Filled missing EXTERNALREFERENCE values where needed.")

    # 🔹 Step 3: Build helper tables
    log.info("⚙️ Building helper tables (QUESTION_HELPER, RESPONSE_HELPER)...")
    try:
        from .helper import get_question_helper, get_rsp_helper
        # Build question helper first
        question_helper = get_question_helper(qcfg.api_token, qcfg.data_center, survey_id)
        # Then pass it into response helper (links Q_KEY correctly)
        rsp_helper = get_rsp_helper(qcfg.api_token, qcfg.data_center, survey_id, question_helper)
        log.info("✅ Helper tables built successfully.")
    except Exception as e:
        log.error("❌ Failed to build helper tables: %s", e)
        raise RuntimeError("Failed to build helper tables; ensure helper builders are ported.") from e

    # 🔹 Step 4: Clean up question label HTML
    log.info("🧹 Cleaning HTML tags from question labels...")
    question_helper = remove_html_tags_from_column(question_helper, "Q_LABEL")

    # 🔹 Step 5: Pivot survey data for upload
    log.info("🔄 Pivoting survey data for database upload...")
    survey_pivoted = pivot_survey_data(survey_df)

    # 🔹 Step 6: Write CSV outputs
    log.info("💾 Writing CSV outputs...")
    root = outdir or appcfg.output_dir
    run_dir = make_timestamped_dir(root, prefix=survey_id)

    write_csvs(
        run_dir,
        survey_data=survey_df,
        survey_data_pivoted=survey_pivoted,
        question_helper=question_helper,
        rsp_helper=rsp_helper,
        email=email_df,
        survey=survey_info_df,
        meta=meta_df,
    )
    log.info("📁 CSV outputs written to %s", run_dir)
    return run_dir


# ---------------------------------------------------------------------
# 🚀 Upload CSVs → Oracle
# ---------------------------------------------------------------------
def upload_dir_to_oracle(
    data_dir: str,
    if_exists: Optional[str] = None,
    batch_size: Optional[int] = None,
) -> None:
    """
    Uploads all generated CSVs from the given directory to Oracle.
    Uses configurable batch size and 'if_exists' mode (append/upsert).
    """
    _, ocfg, _ = get_configs()
    url = oracle_url(ocfg.username, ocfg.password, ocfg.host, ocfg.port, ocfg.sid)
    if_exists = (if_exists or ocfg.if_exists).lower()
    batch_size = batch_size or ocfg.batch_size

    mapping = {
        "rsp_helper.csv": "RESPONSE_HELPER",
        "question_helper.csv": "QUESTION_HELPER",
        "email.csv": "EMAIL",
        "survey.csv": "SURVEY",
        "survey_data_pivoted.csv": "SURVEY_DATA",
    }

    log.info("🚀 Starting Oracle uploads (mode=%s, batch=%s)...", if_exists, batch_size)
    for fname, table in mapping.items():
        fpath = os.path.join(data_dir, fname)
        if os.path.exists(fpath):
            df = pd.read_csv(fpath)
            log.info("📤 Uploading %d rows → %s", len(df), table)
            upload_dataframe_batch(df, table, url, if_exists=if_exists, batch_size=batch_size)
            log.info("✅ Successfully uploaded %s.", table)
        else:
            log.warning("⚠️ File not found, skipping: %s", fpath)

    log.info("🎉 All eligible CSVs uploaded successfully.")
