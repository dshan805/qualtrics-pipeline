import requests
import pandas as pd
import uuid
import sys
from .transforms import remove_html_tags_from_column
from .logging_utils import get_logger

log = get_logger(__name__)


def get_question_helper(api_token: str, data_center: str, survey_id: str) -> pd.DataFrame:
    """
    Pulls question metadata from Qualtrics API.
    Matches original question-helper logic 1:1.
    """
    url = f"https://{data_center}.qualtrics.com/API/v3/surveys/{survey_id}/"
    headers = {"x-api-token": api_token, "Content-Type": "application/json"}

    log.info(f"Fetching survey structure for {survey_id}...")
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        log.error(f"Failed to fetch survey questions ({response.status_code})")
        log.error(response.text)
        sys.exit(1)

    survey_questions = response.json()["result"]["questions"]

    # init lists
    q_type, q_selector, q_label, q_force_response = [], [], [], []
    q_id, q_subid, q_sublabel, q_section_id, q_version = [], [], [], [], []

    # remove DB-type questions
    filtered_survey_questions = {
        k: v for k, v in survey_questions.items()
        if v["questionType"]["type"] != "DB"
    }

    # lngskill prefix preparation
    lngdata = {}
    for _, q in filtered_survey_questions.items():
        if "dmglngacd" in q["questionName"]:
            lngdata = q.get("choices", {})

    # main parsing logic
    for _, q_data in filtered_survey_questions.items():
        q_type_data = q_data["questionType"]
        q_text = q_data["questionText"]
        q_name = q_data["questionName"]
        validation = q_data["validation"]
        sub_q = q_data.get("subQuestions", {})
        choices = q_data.get("choices", {})

        if "dmglngskill" in q_name:
            for lngsub_key, lngsub_value in sub_q.items():
                for lngchoice_key, lngchoice_value in lngdata.items():
                    q_type.append(q_type_data.get("type"))
                    q_selector.append(q_type_data.get("selector"))
                    q_id.append(q_name)
                    q_subid.append(f"{lngchoice_key}_{q_name}_{lngsub_value['recode']}")
                    q_label.append(q_text)
                    q_sublabel.append(
                        f"{lngsub_value['description']} - {lngchoice_value['description']}"
                    )
                    q_force_response.append(validation.get("doesForceResponse"))

        elif sub_q:
            for sub_key, sub_value in sub_q.items():
                q_type.append(q_type_data.get("type"))
                q_selector.append(q_type_data.get("selector"))
                q_id.append(q_name)
                q_subid.append(f"{q_name}_{sub_key}")
                q_label.append(q_text)
                q_sublabel.append(sub_value["description"])
                q_force_response.append(validation.get("doesForceResponse"))

        elif (
            q_type_data.get("selector") in ("MAVR", "SACOL")
            or q_type_data.get("type") in ("RO", "CS")
        ):
            for _, choice_value in choices.items():
                q_type.append(q_type_data.get("type"))
                q_selector.append(q_type_data.get("selector"))
                q_id.append(q_name)
                q_subid.append(f"{q_name}_{choice_value['recode']}")
                q_label.append(q_text)
                q_sublabel.append(choice_value["description"])
                q_force_response.append(validation.get("doesForceResponse"))

        elif (
            q_type_data.get("selector") == "AUTO"
            and q_type_data.get("type") == "TE"
        ):
            q_type.append(q_type_data.get("type"))
            q_selector.append(q_type_data.get("selector"))
            q_id.append(q_name)
            q_subid.append(f"{q_name}_1")
            q_label.append(q_text)
            q_sublabel.append(None)
            q_force_response.append(validation.get("doesForceResponse"))

        else:
            q_type.append(q_type_data.get("type"))
            q_selector.append(q_type_data.get("selector"))
            q_id.append(q_name)
            q_subid.append(q_name)
            q_label.append(q_text)
            q_sublabel.append(None)
            q_force_response.append(validation.get("doesForceResponse"))

    # derive version/section id
    section_ids = [
        "acd", "cam", "cmt", "comm", "cp", "cv", "data", "dmg", "el", "fs",
        "gs", "hsn", "inst", "lg", "mh", "mltry", "ol", "orn", "ovr", "pag",
        "prg", "rcr", "sp", "sr", "wb"
    ]
    q_version, q_section_id = [], []
    for pair in q_id:
        second = pair.split("_")[1] if "_" in pair else ""
        q_version.append(pair.split("_")[0])
        matched_section = next((s for s in section_ids if second.startswith(s)), "")
        q_section_id.append(matched_section)

    # assemble DataFrame
    q_df = pd.DataFrame({
        "Q_VERSION": q_version,
        "Q_TYPE": q_type,
        "Q_SELECTOR": q_selector,
        "Q_ID": q_id,
        "Q_SUBID": q_subid,
        "Q_SECTION_ID": q_section_id,
        "Q_LABEL": q_label,
        "Q_SUBLABEL": q_sublabel,
        "Q_FORCE_RESPONSE": q_force_response
    })

    q_df = remove_html_tags_from_column(q_df, "Q_LABEL")

    # deterministic Q_KEY (instead of random UUID)
    q_df["Q_KEY"] = q_df.apply(
        lambda x: f"{survey_id}_{x['Q_ID']}_{uuid.uuid5(uuid.NAMESPACE_DNS, str(x['Q_LABEL']) + str(x['Q_SUBID']))}",
        axis=1
    )

    new_order = [
        "Q_KEY", "Q_VERSION", "Q_ID", "Q_SUBID",
        "Q_TYPE", "Q_SELECTOR", "Q_SECTION_ID",
        "Q_LABEL", "Q_SUBLABEL", "Q_FORCE_RESPONSE"
    ]
    return q_df[new_order]


def get_rsp_helper(api_token: str, data_center: str, survey_id: str, question_df: pd.DataFrame) -> pd.DataFrame:
    """
    Builds response helper table (matches old logic),
    but now links to Q_KEY from question_helper.
    """
    url = f"https://{data_center}.qualtrics.com/API/v3/surveys/{survey_id}/"
    headers = {"x-api-token": api_token, "Content-Type": "application/json"}

    log.info(f"Fetching response options for {survey_id}...")
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        log.error(f"Failed to fetch survey questions ({response.status_code})")
        log.error(response.text)
        sys.exit(1)

    survey_questions = response.json()["result"]["questions"]

    rows = []
    filtered = {
        k: v for k, v in survey_questions.items()
        if v["questionType"]["type"] != "DB"
    }

    for _, q_data in filtered.items():
        q_name = q_data["questionName"]
        q_type_data = q_data["questionType"]
        choices = q_data.get("choices", {})

        if (
            q_type_data.get("selector") in ("SAVR", "SACOL")
            or q_type_data.get("type") == "Matrix"
        ):
            for _, choice_value in choices.items():
                subid = f"{q_name}_{choice_value['recode']}"
                rows.append({
                    "Q_ID": q_name,
                    "Q_SUBID": subid,
                    "RSP_VALUE": str(choice_value["recode"]),
                    "RSP_LABEL": choice_value["description"]
                })

    r_df = pd.DataFrame(rows)

    # link to Q_KEY from question helper
    r_df = r_df.merge(
        question_df[["Q_KEY", "Q_SUBID"]],
        on="Q_SUBID",
        how="left"
    )

    r_df["RSP_KEY"] = [f"{survey_id}rsp_{uuid.uuid4()}" for _ in range(len(r_df))]

    new_order = ["RSP_KEY", "Q_KEY", "Q_ID", "Q_SUBID", "RSP_VALUE", "RSP_LABEL"]
    return r_df[new_order]
