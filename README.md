# 🧠 SEER Survey Pipeline (Refactor)

A **production-grade refactor** of the SEER Datamart & Automation Suite.  
This version replaces all manual inputs with `.env` configuration, provides a robust CLI for data extraction and upload, and integrates seamlessly with **Oracle XE** for automated database ingestion.

---

## 🚀 Key Features

- **Environment-driven configuration** — all credentials and settings stored in `.env`  
- **Modern modular architecture** (`seer_pipeline/`) for clarity and scalability  
- **Comprehensive logging** — console + rotating file handler with size & backup rotation  
- **Automated Oracle ingestion** with batch inserts and `--if-exists` behavior control  
- **Type hints and docstrings** for maintainable, production-ready code  
- **SQLAlchemy 1.4.39 pinned** — avoids breaking changes from v2.x  
- **Database management tools** under `/db/` for schema setup and FK creation  

---

## ⚙️ Installation

```bash
# Create and activate virtual environment
py -3.12 -m venv .venv
.venv\Scripts\activate   # Windows
set PYTHONPATH=%CD%\src

# source .venv/bin/activate  # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment variables
cp .env.example .env
```

Then open `.env` and configure your:
- Oracle credentials (username, password, host, service name)  
- Qualtrics API credentials  
- Logging preferences  

---

## 💻 Command-Line Interface (CLI)

The CLI provides three main commands for running the full pipeline or selected steps.

### 1️⃣ Pull survey data from Qualtrics
```bash
python -m seer_pipeline.cli pull-all   --survey-name "Exact Qualtrics Survey Name"   --end-date 2025-09-30   --outdir ./outputs
```
If you already know the survey ID, use `--survey-id` instead of `--survey-name`.

---

### 2️⃣ Upload processed data to Oracle
```bash
python -m seer_pipeline.cli upload-oracle   --data-dir ./outputs/<timestamped_folder>   --if-exists append   --batch-size 5000
```

---

### 3️⃣ Run end-to-end (pull → transform → upload)
```bash
python -m seer_pipeline.cli run   --survey-name "Exact Qualtrics Survey Name"   --end-date 2025-09-30   --outdir ./outputs   --if-exists append   --batch-size 5000
```

---

## 📦 Generated Outputs

| File | Description |
|------|--------------|
| `survey_data.csv` | Raw Qualtrics response data |
| `survey_data_pivoted.csv` | Pivoted survey data (for Tableau) |
| `question_helper.csv` | Survey question metadata |
| `rsp_helper.csv` | Response mappings |
| `email.csv` | Distribution summary |
| `survey.csv` | Survey-level information |
| `meta.csv` | Metadata such as timestamps and participants |

All files are saved under a **timestamped output folder**, e.g.:
```
outputs/
└── SV_12345_2025-11-10_210540/
    ├── survey_data.csv
    ├── question_helper.csv
    └── ...
```

---

## 🧾 Logging

Logs are written both to the console and a rotating file handler.

```env
LOG_LEVEL=INFO
LOG_DIR=./logs
LOG_FILE=seer.log
```

- Rotation: 10 MB per file  
- Retention: 5 backup files  
- Directory auto-created on first run  

---

## 🗄️ Database Setup (Oracle XE)

The `/db` folder contains everything required to initialize or update your Oracle schema.

### Create all tables and relationships
```bash
python db/manage_db.py init
```

### Create tables only
```bash
python db/manage_db.py create-tables
```

### Add or refresh foreign keys
```bash
python db/manage_db.py add-fks
```

Full table structures and data types are documented in:  
📄 [`docs/Database_Schema.md`](docs/Database_Schema.md)

---

## 🧱 Project Structure

```
seer-pipeline/
│
├── src/
│   └── seer_pipeline/
│       ├── cli.py
│       ├── config.py
│       ├── db.py
│       ├── io_utils.py
│       ├── logging_utils.py
│       ├── pipeline.py
│       ├── qualtrics.py
│       └── transforms.py
│
├── db/
│   ├── manage_db.py
│   └── schema/
│       ├── 02_create_tables.sql
│       └── 03_add_foreign_keys.sql
│
├── docs/
│   └── Database_Schema.md
│
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🧩 Dependencies

| Library | Purpose |
|----------|----------|
| `sqlalchemy==1.4.39` | ORM + database connectivity |
| `oracledb` | Oracle DB driver (thin mode) |
| `pandas` | Data wrangling and CSV export |
| `requests` | Qualtrics API integration |
| `tqdm` | Progress visualization |
| `beautifulsoup4` | HTML cleanup for survey text |
| `python-dotenv` | Environment configuration loader |

---


