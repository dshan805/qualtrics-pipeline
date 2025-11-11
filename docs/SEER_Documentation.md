# SEER Database & Automation Project Documentation

---

## 🎯 Goals

### 1. Construct a Centralized SEER Data Infrastructure
- Establish a unified database for all SEER-related surveys.
- Eliminate redundancies and inconsistencies across multiple projects.
- Enable trend analysis and year-over-year comparison.

### 2. Improve Team Efficiency and Automation
- Build automated data pipelines for Qualtrics → Oracle ingestion.
- Centralize datasets for Tableau dashboard automation.
- Automate annual report generation using R Markdown or Jupyter Notebooks.

### 3. Streamline Tableau Dashboard Integration
Previously, each survey year (e.g., NUBC 2019, UES 2020) required a separate dashboard.  
With SEER DB, dashboards now dynamically connect to the live Oracle tables, ensuring automatic updates once data is uploaded.

---

## 🏗️ Infrastructure Overview

**Technologies Used:**
- Oracle XE / Oracle DB (production)
- SQLAlchemy + cx_Oracle for Python integration
- Qualtrics API for survey data pulls
- Pandas for ETL transformations
- Tableau (live connection for visualization)
- Python-dotenv for environment management
- Logging with RotatingFileHandler

---

## 🧩 Variable Naming Conventions

- **SURVEY_DATA** → Raw responses (wide → long form)
- **QUESTION_HELPER** → Metadata for question text, type, and ID
- **RESPONSE_HELPER** → Label-value mapping for coded responses
- **SURVEY_SECTION** → Question grouping information
- **COHORT** → Student demographics and participation metadata
- **SURVEY** → Survey metadata (start/end date, group, ID)
- **EMAIL** → Distribution and delivery stats for invitations

**General Rules:**
- All table and column names are uppercase.
- Primary keys follow unique reference conventions (e.g., `Q_KEY`, `RSP_KEY`).
- VARCHAR2 fields use flexible lengths (4000 for text-heavy fields).

---

## 📋 Tables and Attributes

A detailed schema is available in [`Database_Schema.md`](Database_Schema.md).  
Below is a high-level summary:

| Table | Description |
|--------|--------------|
| SURVEY_DATA | Stores respondent-level survey responses |
| QUESTION_HELPER | Defines question metadata and identifiers |
| RESPONSE_HELPER | Maps response values to labels |
| SURVEY_SECTION | Defines logical survey sections |
| COHORT | Holds student attributes and metadata |
| SURVEY | Stores survey metadata (ID, name, start/end) |
| EMAIL | Stores Qualtrics distribution metrics |

---

## ⚙️ ETL Pipeline Overview

**1. Extract (Qualtrics API)**  
- Connects using Qualtrics API token and data center.  
- Retrieves survey structure (metadata, questions, and responses).

**2. Transform (Pandas)**  
- Normalizes question keys, response maps, and subquestions.  
- Flattens nested JSON payloads into tabular CSVs.

**3. Load (Oracle via SQLAlchemy)**  
- Uploads processed DataFrames into Oracle using `to_sql()`.
- Batch size and behavior (`append` or `replace`) controlled by `.env`.

**Sample Load Function:**
```python
upload_dataframe_batch(
    df=survey_data,
    table_name="SURVEY_DATA",
    db_url=oracle_url,
    if_exists="append",
    batch_size=5000
)
```

---

## 🧮 Execution Flow

| Step | Script | Description |
|------|---------|-------------|
| 1 | `seer_pipeline/cli.py` | CLI entry point for running pipeline |
| 2 | `seer_pipeline/pipeline.py` | Coordinates extract, transform, load |
| 3 | `seer_pipeline/io_utils.py` | Handles CSV writing and folder structure |
| 4 | `seer_pipeline/db.py` | Uploads DataFrames into Oracle |
| 5 | `seer_pipeline/config.py` | Loads `.env` credentials into dataclass |
| 6 | `seer_pipeline/logging_utils.py` | Sets up rotating log handler |

---

## 🧠 Future Work

- Integrate incremental load logic (detect and skip existing records).
- Build audit tables for data versioning and QC checks.
- Add unit tests for ETL validation (pytest-based).
- Extend CLI to support partial loads by survey section.

---

## 📚 Resources

- [Qualtrics API Reference](https://api.qualtrics.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/en/14/)
- [cx_Oracle Documentation](https://cx-oracle.readthedocs.io/en/latest/)
