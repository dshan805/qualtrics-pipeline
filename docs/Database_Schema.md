# Database Schema — SEER Pipeline

This document defines the schema, primary keys, and foreign key relationships used in the SEER Oracle database.

---

## 🗄️ Tables Overview

### 1. SURVEY_DATA
| Column | Type | Key | Description |
|---------|------|-----|-------------|
| EXTERNALREFERENCE | VARCHAR2(50) | FK → COHORT.EXTERNALDATAREFERENCE | Participant reference |
| Q_SUBID | VARCHAR2(50) | PK | Subquestion key |
| RSP_VAL | VARCHAR2(4000) | | Response value |

### 2. QUESTION_HELPER
| Column | Type | Key | Description |
|---------|------|-----|-------------|
| Q_KEY | VARCHAR2(255) | PK | Question unique key |
| Q_VERSION | VARCHAR2(20) | | Version |
| Q_ID | VARCHAR2(50) | | Question ID |
| Q_SUBID | VARCHAR2(100) | | Sub-question ID |
| Q_TYPE | VARCHAR2(20) | | Question type |
| Q_SELECTOR | VARCHAR2(50) | | Selector |
| Q_SECTION_ID | VARCHAR2(20) | FK → SURVEY_SECTION.SECTION_ID | Section link |
| Q_LABEL | VARCHAR2(4000) | | Question label |
| Q_SUBLABEL | VARCHAR2(4000) | | Sub-question label |
| Q_FORCE_RESPONSE | VARCHAR2(10) | | Force response flag |

### 3. RESPONSE_HELPER
| Column | Type | Key | Description |
|---------|------|-----|-------------|
| RSP_KEY | VARCHAR2(255 CHAR) | PK | Response key |
| Q_ID | VARCHAR2(255 CHAR) | FK → QUESTION_HELPER.Q_ID | Question reference |
| RSP_VALUE | VARCHAR2(255 CHAR) | | Response code |
| RSP_LABEL | VARCHAR2(255 CHAR) | | Response label |

### 4. SURVEY_SECTION
| Column | Type | Key | Description |
|---------|------|-----|-------------|
| SECTION_ID | VARCHAR2(255 CHAR) | PK | Section unique ID |
| SECTION_LABEL | VARCHAR2(255 CHAR) | | Section label |

### 5. COHORT
| Column | Type | Key | Description |
|---------|------|-----|-------------|
| EXTERNALDATAREFERENCE | VARCHAR2(4000) | PK | Participant reference |
| STUDNUM | VARCHAR2(4000) | | Student number |
| CAMPUS | VARCHAR2(4000) | | Campus code |
| FACULTY_CODE | VARCHAR2(4000) | | Faculty |
| PROGRAM_CODE | VARCHAR2(4000) | | Program |
| STARTDATE | VARCHAR2(255) | | Start date |
| ENDDATE | VARCHAR2(255) | | End date |
| PROGRESS | NUMBER | | Survey progress |
| FINISHED | NUMBER | | Completion flag |

### 6. SURVEY
| Column | Type | Key | Description |
|---------|------|-----|-------------|
| SURVEY_ID | VARCHAR2(4000) | PK | Survey unique ID |
| SURVEY_NAME | VARCHAR2(4000) | | Name |
| SURVEY_GROUP | VARCHAR2(4000) | | Group |
| SURVEY_START_DATE | VARCHAR2(50) | | Start date |
| SURVEY_END_DATE | VARCHAR2(50) | | End date |

### 7. EMAIL
| Column | Type | Key | Description |
|---------|------|-----|-------------|
| ID | VARCHAR2(50) | PK | Email record ID |
| PARENTDISTRIBUTIONID | VARCHAR2(50) | | Parent ID |
| SURVEYID | VARCHAR2(50) | FK → SURVEY.SURVEY_ID | Related survey |
| SENDDATE | VARCHAR2(50) | | Sent date |
| SENT | NUMBER | | Sent count |
| OPENED | NUMBER | | Open count |
| FINISHED | NUMBER | | Completion count |

---

## 🔗 Foreign Key Relationships

| Source Table | Source Column | Target Table | Target Column |
|---------------|----------------|---------------|----------------|
| SURVEY_DATA | EXTERNALREFERENCE | COHORT | EXTERNALDATAREFERENCE |
| SURVEY_DATA | Q_SUBID | QUESTION_HELPER | Q_SUBID |
| QUESTION_HELPER | Q_SECTION_ID | SURVEY_SECTION | SECTION_ID |
| RESPONSE_HELPER | Q_ID | QUESTION_HELPER | Q_ID |
| EMAIL | SURVEYID | SURVEY | SURVEY_ID |

---

## ⚙️ Initialization Scripts

All schema initialization and foreign key creation scripts are stored under `db/schema/`:

```
db/
└── schema/
    ├── 01_create_user.sql
    ├── 02_create_tables.sql
    └── 03_add_foreign_keys.sql
```

Run all via:

```bash
python db/manage_db.py init
```

---

**Maintainer:** David Han  
**Version:** 1.0 (Oracle XE compatible)
