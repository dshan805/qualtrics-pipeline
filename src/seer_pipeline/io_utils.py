
import os
from datetime import datetime
import pandas as pd

def make_timestamped_dir(root: str, prefix: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    outdir = os.path.join(root, f"{prefix}_{ts}")
    os.makedirs(outdir, exist_ok=True)
    return outdir

def write_csvs(outdir: str, **frames) -> None:
    os.makedirs(outdir, exist_ok=True)
    for name, df in frames.items():
        if isinstance(df, pd.DataFrame):
            df.to_csv(os.path.join(outdir, f"{name}.csv"), index=False)
