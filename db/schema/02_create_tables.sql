-- Primary keys: Q_KEY, RSP_KEY, EXTERNALDATAREFERENCE, SURVEYID, ID, SECTION_ID

-- SURVEY_DATA
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count FROM user_tables WHERE table_name = 'SURVEY_DATA';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      CREATE TABLE SURVEY_DATA (
        EXTERNALREFERENCE   VARCHAR2(50),
        Q_SUBID             VARCHAR2(50),
        RSP_VAL             VARCHAR2(4000),
        CONSTRAINT SURVEY_DATA_PK PRIMARY KEY (EXTERNALREFERENCE, Q_SUBID)
      )';
  END IF;
END;
/
-- QUESTION_HELPER
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count FROM user_tables WHERE table_name = 'QUESTION_HELPER';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      CREATE TABLE QUESTION_HELPER (
        Q_KEY             VARCHAR2(255) PRIMARY KEY,
        Q_VERSION         VARCHAR2(20),
        Q_ID              VARCHAR2(50),
        Q_SUBID           VARCHAR2(100),
        Q_TYPE            VARCHAR2(20),
        Q_SELECTOR        VARCHAR2(50),
        Q_SECTION_ID      VARCHAR2(20),
        Q_LABEL           VARCHAR2(4000),
        Q_SUBLABEL        VARCHAR2(4000),
        Q_FORCE_RESPONSE  VARCHAR2(10)
      )';
  END IF;
END;
/
-- RESPONSE_HELPER
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count FROM user_tables WHERE table_name = 'RESPONSE_HELPER';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      CREATE TABLE RESPONSE_HELPER (
        RSP_KEY    VARCHAR2(255 CHAR) PRIMARY KEY,
        Q_ID       VARCHAR2(255 CHAR),
        RSP_VALUE  VARCHAR2(255 CHAR),
        RSP_LABEL  VARCHAR2(255 CHAR)
      )';
  END IF;
END;
/
-- SURVEY_SECTION
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count FROM user_tables WHERE table_name = 'SURVEY_SECTION';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      CREATE TABLE SURVEY_SECTION (
        SECTION_ID     VARCHAR2(255 CHAR) PRIMARY KEY,
        SECTION_LABEL  VARCHAR2(255 CHAR)
      )';
  END IF;
END;
/
-- COHORT
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count FROM user_tables WHERE table_name = 'COHORT';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      CREATE TABLE COHORT (
        EXTERNALDATAREFERENCE        VARCHAR2(4000) PRIMARY KEY,
        STUDNUM                      VARCHAR2(4000),
        CAMPUS                       VARCHAR2(4000),
        FACULTY_CODE                 VARCHAR2(4000),
        FACULTY_CODE_STAT            VARCHAR2(4000),
        PROGRAM_CODE                 VARCHAR2(4000),
        VANTAGE_COLLEGE              VARCHAR2(4000),
        BIRTH_DATE                   VARCHAR2(4000),
        ISI_STATUS                   VARCHAR2(4000),
        INTERNATIONAL_DOMESTIC_CODE  VARCHAR2(4000),
        VISA_TYPE_CODE               VARCHAR2(4000),
        CITIZENSHIP_CODE             VARCHAR2(4000),
        LAST_INST_CD                 VARCHAR2(4000),
        LAST_INST_LEVEL              VARCHAR2(4000),
        LAST_INST_TYPE               VARCHAR2(4000),
        LAST_INST_DESCRIPTION        VARCHAR2(4000),
        LAST_INST_PROVINCE           VARCHAR2(4000),
        LAST_INST_COUNTRY            VARCHAR2(4000),
        SURVEY_ID                    VARCHAR2(4000),
        CREDENTIAL_TYPE              VARCHAR2(4000),
        STUDENT_LEVEL                VARCHAR2(4000),
        PROGRAM_START_YEAR           VARCHAR2(4000),
        SESSION_YEAR                 VARCHAR2(4000),
        SESSION_CODE                 VARCHAR2(4000),
        FULL_PROGRAM                 VARCHAR2(4000),
        PROGRAM_YEAR_LEVEL           VARCHAR2(4000),
        BASIS_OF_ADMISSION_CODE      VARCHAR2(4000),
        ABORIGINAL_FLAG              VARCHAR2(4000),
        CITIZENSHIP_COUNTRY          VARCHAR2(4000),
        CITIZENSHIP_REGION           VARCHAR2(4000),
        STARTDATE                    VARCHAR2(255),
        ENDDATE                      VARCHAR2(255),
        PROGRESS                     NUMBER,
        DURATION_SECONDS             NUMBER,
        FINISHED                     NUMBER,
        RECORDED_DATE                VARCHAR2(255),
        PARTICIPATION                VARCHAR2(255)
      )';
  END IF;
END;
/
-- SURVEY
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count FROM user_tables WHERE table_name = 'SURVEY';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      CREATE TABLE SURVEY (
        SURVEY_ID          VARCHAR2(4000) PRIMARY KEY,
        SURVEY_NAME        VARCHAR2(4000),
        SURVEY_GROUP       VARCHAR2(4000),
        SURVEY_START_DATE  VARCHAR2(50),
        SURVEY_END_DATE    VARCHAR2(50)
      )';
  END IF;
END;
/
-- EMAIL
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count FROM user_tables WHERE table_name = 'EMAIL';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      CREATE TABLE EMAIL (
        ID                    VARCHAR2(50) PRIMARY KEY,
        PARENTDISTRIBUTIONID  VARCHAR2(50),
        OWNERID               VARCHAR2(50),
        REQUESTSTATUS         VARCHAR2(20),
        REQUESTTYPE           VARCHAR2(20),
        SENDDATE              VARCHAR2(50),
        FROMEMAIL             VARCHAR2(255),
        REPLYTOEMAIL          VARCHAR2(255),
        FROMNAME              VARCHAR2(255),
        SUBJECT               VARCHAR2(255),
        SURVEYID              VARCHAR2(50),
        SENT                  NUMBER,
        FAILED                NUMBER,
        STARTED               NUMBER,
        BOUNCED               NUMBER,
        OPENED                NUMBER,
        SKIPPED               NUMBER,
        FINISHED              NUMBER,
        COMPLAINTS            NUMBER,
        BLOCKED               NUMBER
      )';
  END IF;
END;
/
