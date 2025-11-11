-- 03_add_foreign_keys.sql
-- Adds FKs after tables exist. All checks are idempotent.

------------------------------------------------------------
-- QUESTION_HELPER.Q_SECTION_ID  -> SURVEY_SECTION.SECTION_ID
------------------------------------------------------------
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count
  FROM user_constraints
  WHERE constraint_name = 'FK_QH_SECTION' AND constraint_type = 'R';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      ALTER TABLE QUESTION_HELPER
      ADD CONSTRAINT FK_QH_SECTION
      FOREIGN KEY (Q_SECTION_ID)
      REFERENCES SURVEY_SECTION (SECTION_ID)
    ';
  END IF;
END;
/
------------------------------------------------------------
-- COHORT.SURVEY_ID             -> SURVEY.SURVEY_ID
------------------------------------------------------------
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count
  FROM user_constraints
  WHERE constraint_name = 'FK_COHORT_SURVEY' AND constraint_type = 'R';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      ALTER TABLE COHORT
      ADD CONSTRAINT FK_COHORT_SURVEY
      FOREIGN KEY (SURVEY_ID)
      REFERENCES SURVEY (SURVEY_ID)
    ';
  END IF;
END;
/
------------------------------------------------------------
-- EMAIL.SURVEYID               -> SURVEY.SURVEY_ID
------------------------------------------------------------
DECLARE v_count INTEGER; BEGIN
  SELECT COUNT(*) INTO v_count
  FROM user_constraints
  WHERE constraint_name = 'FK_EMAIL_SURVEY' AND constraint_type = 'R';
  IF v_count = 0 THEN
    EXECUTE IMMEDIATE '
      ALTER TABLE EMAIL
      ADD CONSTRAINT FK_EMAIL_SURVEY
      FOREIGN KEY (SURVEYID)
      REFERENCES SURVEY (SURVEY_ID)
    ';
  END IF;
END;
/
