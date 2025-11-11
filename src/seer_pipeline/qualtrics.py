# src/seer_pipeline/qualtrics.py

from typing import Optional, List, Dict
import requests
import pandas as pd
import numpy as np
from datetime import datetime
import QualtricsAPI
from QualtricsAPI.Survey import Responses
from QualtricsAPI.Survey import Credentials   
from QualtricsAPI.Survey import Distributions
from .logging_utils import get_logger

log = get_logger(__name__)

class QualtricsClient:
    def __init__(self, api_token: str, data_center: str = "ca1") -> None:
        if not api_token:
            raise ValueError("QUALTRICS_API_TOKEN is required")
        if not data_center:
            raise ValueError("QUALTRICS_DATA_CENTER is required")

        self.api_token = api_token
        self.data_center = data_center

        # Configure the QualtricsAPI library’s global creds
        cred = Credentials()
        cred.qualtrics_api_credentials(token=api_token, data_center=data_center)

        self.base_url = f"https://{data_center}.qualtrics.com/API/v3/"
        self.headers = {"X-API-Token": api_token, "Content-Type": "application/json"}

        # Preflight: ensure token + DC are valid and API returns an object with "result"
        self._assert_api_ready()

    def _assert_api_ready(self) -> None:
        try:
            r = requests.get(self.base_url + "surveys", headers=self.headers, timeout=30)
            r.raise_for_status()
            j = r.json()
            if "result" not in j:
                raise RuntimeError(f"Qualtrics API did not return 'result': {j}")
        except requests.HTTPError as e:
            body = None
            try:
                body = e.response.json()
            except Exception:
                body = e.response.text if e.response is not None else str(e)
            raise RuntimeError(
                f"Qualtrics credentials check failed. HTTP {e.response.status_code if e.response else '??'}: {body}"
            ) from e

    def get_survey_id_by_name(self, survey_name: str) -> str:
        resp = requests.get(self.base_url + "surveys", headers=self.headers, timeout=30)
        resp.raise_for_status()
        surveys = resp.json().get("result", {}).get("elements", [])
        for s in surveys:
            if s.get("name") == survey_name:
                return s.get("id")
        raise ValueError(f"Survey not found: {survey_name}")

    def get_survey_questions_json(self, survey_id: str) -> Dict:
        url = f"{self.base_url}surveys/{survey_id}/"
        resp = requests.get(url, headers=self.headers, timeout=60)
        resp.raise_for_status()
        j = resp.json()
        if "result" not in j:
            raise RuntimeError(f"Unexpected response for survey questions: {j}")
        return j["result"].get("questions", {})

    def get_survey_data_raw(self, survey_id: str) -> pd.DataFrame:
        """
        Use QualtricsAPI Responses() like your original code.
        If the library returns an error payload (no 'result'), we surface it cleanly.
        """
        try:
            df = Responses().get_survey_responses(survey=survey_id)
        except Exception as e:
            # Try to fetch the more explicit error by hitting the export endpoint directly
            # to show you the real body instead of KeyError
            try:
                test = requests.post(
                    self.base_url + f"surveys/{survey_id}/export-responses",
                    headers=self.headers,
                    json={"format": "csv"},
                    timeout=60,
                )
                err_payload = test.text
            except Exception:
                err_payload = str(e)
            raise RuntimeError(
                f"Qualtrics Responses() failed. Likely token/DC/scope or survey access issue.\n"
                f"Underlying response:\n{err_payload}"
            ) from e

        # Keep your original two-row header drop
        df = df[2:]

        meta_cols = [
            'StartDate', 'EndDate', 'Status', 'IPAddress', 'Progress',
            'Duration (in seconds)', 'Finished', 'RecordedDate', 'ResponseId',
            'RecipientLastName', 'RecipientFirstName', 'RecipientEmail', 'LocationLatitude',
            'LocationLongitude', 'DistributionChannel', 'UserLanguage', 'CAMPUS', 'CAMPUS_REGION',
            'FACULTY_CODE', 'FACULTY_NAME', 'ISI_STATUS', 'FirstName', 'LastName'
        ]
        return df.drop(columns=meta_cols, errors="ignore")

    def get_meta_data(self, survey_id: str) -> pd.DataFrame:
        meta = Responses().get_survey_responses(survey=survey_id)
        meta = meta[2:]
        meta['participation'] = np.where(
            pd.to_numeric(meta['Progress'], errors="coerce") > 0, "participated", "did not participate"
        )
        keep = [
            'ExternalReference', 'StartDate', 'EndDate', 'Progress',
            'Duration (in seconds)', 'Finished', 'RecordedDate', 'participation'
        ]
        return meta[keep]

    def list_distributions(self, survey_id: str) -> pd.DataFrame:
        d = Distributions()
        email_df = d.list_distributions(survey=survey_id)
        cols = [
            'id','parentDistributionId','ownerId','requestStatus','requestType','sendDate',
            'fromEmail','replyToEmail','fromName','subject','surveyId','sent','failed','started',
            'bounced','opened','skipped','finished','complaints','blocked'
        ]
        email_df = email_df[cols]
        email_df.columns = email_df.columns.str.upper()
        return email_df

    def get_survey_info(self, survey_id: str, end_date: str) -> pd.DataFrame:
        # Fetch surveys list to resolve name + derive group
        resp = requests.get(self.base_url + "surveys", headers=self.headers, timeout=60)
        resp.raise_for_status()
        j = resp.json()
        if "result" not in j:
            raise RuntimeError(f"Unexpected /surveys payload: {j}")

        survey_ids: List[str] = []
        survey_names: List[str] = []
        survey_groups: List[str] = []
        survey_start_dates: List[str] = []
        survey_end_dates: List[str] = []

        for s in j["result"].get("elements", []):
            if s.get("id") == survey_id:
                survey_ids.append(s.get("id"))
                survey_names.append(s.get("name"))

        if survey_names:
            survey_group_dict = {"NUBC": "NUBC", "New": "NUBC", "UES": "UES", "Undergraduate": "UES"}
            for nm in survey_names:
                grp = None
                for prefix, g in survey_group_dict.items():
                    if nm and nm.startswith(prefix):
                        grp = g
                        break
                survey_groups.append(grp or "UNKNOWN")

        # Try distributions → Invite sendDate
        start_date_str: Optional[str] = None
        try:
            email_df = self.list_distributions(survey_id)
            send_dates = email_df.loc[email_df["REQUESTTYPE"] == "Invite", "SENDDATE"].tolist()
            if send_dates:
                # e.g. '2025-01-10T18:02:15Z'
                send_dt = datetime.strptime(send_dates[0], '%Y-%m-%dT%H:%M:%SZ')
                start_date_str = send_dt.strftime('%Y-%m-%d')
        except Exception as e:
            log.warning("Distributions lookup failed or empty; will try responses for start date. %s", e)

        # Fallback: earliest RecordedDate (or StartDate) from responses if no Invite distribution
        if not start_date_str:
            try:
                meta = Responses().get_survey_responses(survey=survey_id)
                meta = meta[2:]
                # Prefer RecordedDate; if missing, try StartDate
                date_series = None
                for col in ["RecordedDate", "StartDate"]:
                    if col in meta.columns:
                        # Allow both 'YYYY-MM-DD HH:MM:SS' and ISO 'Z'
                        date_series = pd.to_datetime(meta[col], errors="coerce", utc=True)
                        if date_series.notna().any():
                            break
                if date_series is not None and date_series.notna().any():
                    start_date_str = date_series.min().date().isoformat()
                    log.info("Using earliest response date as start: %s", start_date_str)
            except Exception as e:
                log.warning("Response-based start date fallback failed: %s", e)

        # Last resort: today
        if not start_date_str:
            start_date_str = datetime.utcnow().date().isoformat()
            log.info("No distributions or response dates found; defaulting start date to today: %s", start_date_str)

        # Validate and set end date
        try:
            end_obj = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError as e:
            raise ValueError("end_date must be YYYY-MM-DD") from e
        survey_start_dates.append(start_date_str)
        survey_end_dates.append(end_obj.strftime("%Y-%m-%d"))

        if datetime.strptime(survey_start_dates[0], "%Y-%m-%d") > end_obj:
            raise ValueError("Survey start date cannot be later than end date.")

        return pd.DataFrame({
            "SURVEY_ID": survey_ids,
            "SURVEY_NAME": survey_names,
            "SURVEY_GROUP": survey_groups,
            "SURVEY_START_DATE": survey_start_dates,
            "SURVEY_END_DATE": survey_end_dates,
        })