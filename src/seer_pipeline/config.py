
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass
class QualtricsConfig:
    api_token: str = os.getenv("QUALTRICS_API_TOKEN", "")
    data_center: str = os.getenv("QUALTRICS_DATA_CENTER", "ca1")

@dataclass
class OracleConfig:
    username: str = os.getenv("ORACLE_USERNAME", "")
    password: str = os.getenv("ORACLE_PASSWORD", "")
    host: str = os.getenv("ORACLE_HOST", "")
    port: str = os.getenv("ORACLE_PORT", "1526")
    sid: str = os.getenv("ORACLE_SID", "")
    if_exists: str = os.getenv("ORACLE_IF_EXISTS", "append")
    batch_size: int = int(os.getenv("ORACLE_BATCH_SIZE", "5000"))

@dataclass
class AppConfig:
    output_dir: str = os.getenv("OUTPUT_DIR", "./outputs")

def get_configs():
    return QualtricsConfig(), OracleConfig(), AppConfig()
