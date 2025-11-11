
import pandas as pd
from bs4 import BeautifulSoup
import uuid

def fill_missing_externalrefs(df, survey_id: str):
    """
    Ensure ExternalReference column exists and contains unique placeholders for anonymous responses.
    """
    # Keep consistent casing
    if "ExternalReference" not in df.columns:
        df["ExternalReference"] = None

    def _generate_fake_ref(val):
        if pd.isna(val) or str(val).strip() == "":
            return f"ANON_{survey_id}_{uuid.uuid4().hex[:8]}"
        return val

    df["ExternalReference"] = df["ExternalReference"].apply(_generate_fake_ref)
    return df

def float_to_string_without_decimal(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    else:
        return str(value)

def pivot_survey_data(survey_df: pd.DataFrame) -> pd.DataFrame:
    df = pd.melt(
        survey_df,
        id_vars=["ExternalReference"],
        var_name="Q_SUBID",
        value_name="RSP_VAL"
    )
    df["RSP_VAL"] = df["RSP_VAL"].apply(float_to_string_without_decimal)
    df.columns = df.columns.str.upper()
    return df

def remove_html_tags_from_column(df: pd.DataFrame, col_name: str) -> pd.DataFrame:
    """
    Remove HTML tags from a required column (must exist), same behavior as old script.
    """
    if col_name not in df.columns:
        raise KeyError(f"Column '{col_name}' not found in DataFrame.")

    def strip_html(text):
        # Match old behavior exactly — treat every value as string, remove HTML tags
        soup = BeautifulSoup(str(text), "html.parser")
        return soup.get_text()

    df[col_name] = df[col_name].astype(str).apply(strip_html)
    return df