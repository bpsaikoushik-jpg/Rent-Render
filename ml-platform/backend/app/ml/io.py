"""Shared dataset I/O: robust reading of user-uploaded files and writing
of derived dataset versions. Used by both the dataset module and the
cleaning module so file-format handling lives in exactly one place.
"""
from pathlib import Path

import pandas as pd

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def _read_csv_robust(path: Path) -> pd.DataFrame:
    """Real-world CSVs vary in encoding and delimiter. Try the common
    combinations before giving up, instead of failing on the first byte
    that isn't UTF-8 or the first row that doesn't split on a comma."""
    encodings = ("utf-8", "utf-8-sig", "latin-1", "cp1252")
    last_error: Exception | None = None
    for encoding in encodings:
        try:
            return pd.read_csv(path, encoding=encoding, sep=None, engine="python")
        except (UnicodeDecodeError, pd.errors.ParserError) as exc:
            last_error = exc
            continue
    raise ValueError(f"Could not parse CSV with any supported encoding/delimiter: {last_error}")


def read_dataframe(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _read_csv_robust(path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    raise ValueError(f"Unsupported file type: {suffix}")


def write_dataframe_csv(df: pd.DataFrame, path: Path) -> None:
    """Every derived dataset version is written as CSV regardless of the
    original format — keeps downstream modules (cleaning, EDA, training)
    from having to special-case xlsx."""
    df.to_csv(path, index=False, encoding="utf-8")
