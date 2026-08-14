"""Business logic for dataset upload, storage and profiling.

Routers call into this module; this module calls into app.ml for the
actual pandas/numpy analysis so the ML logic stays reusable and testable
independent of FastAPI.
"""
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from app.core.config import get_settings
from app.ml.io import SUPPORTED_EXTENSIONS, read_dataframe, write_dataframe_csv
from app.ml.profiling import build_dataset_summary
from app.schemas.dataset import DatasetListItem, DatasetSummary

settings = get_settings()


def save_and_profile_dataset(filename: str, content: bytes) -> DatasetSummary:
    """Persist an uploaded file to disk and return its full profile.

    Raises ValueError for unsupported extensions or unreadable files —
    the router translates that into a 400 response.
    """
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{suffix}'. Supported: {sorted(SUPPORTED_EXTENSIONS)}"
        )

    dataset_id = str(uuid.uuid4())
    stored_path = settings.datasets_dir / f"{dataset_id}{suffix}"
    stored_path.write_bytes(content)

    df = read_dataframe(stored_path)
    summary = build_dataset_summary(dataset_id=dataset_id, filename=filename, df=df)

    write_dataset_metadata(dataset_id=dataset_id, filename=filename, summary=summary)
    return summary


def write_dataset_metadata(
    dataset_id: str,
    filename: str,
    summary: DatasetSummary,
    parent_dataset_id: str | None = None,
    version: int = 1,
    derived_by: str | None = None,
) -> None:
    """Sidecar metadata so list_datasets() doesn't need to re-parse every
    file, and so lineage (parent/version/derived_by) survives restarts."""
    meta_path = settings.datasets_dir / f"{dataset_id}.meta.json"
    meta_path.write_text(
        DatasetListItem(
            dataset_id=dataset_id,
            filename=filename,
            rows=summary.rows,
            columns=summary.columns,
            uploaded_at=datetime.now(timezone.utc).isoformat(),
            parent_dataset_id=parent_dataset_id,
            version=version,
            derived_by=derived_by,
        ).model_dump_json()
    )


def list_datasets() -> list[DatasetListItem]:
    items: list[DatasetListItem] = []
    for meta_path in sorted(settings.datasets_dir.glob("*.meta.json")):
        items.append(DatasetListItem.model_validate_json(meta_path.read_text()))
    return items


def get_dataset_metadata(dataset_id: str) -> DatasetListItem | None:
    meta_path = settings.datasets_dir / f"{dataset_id}.meta.json"
    if not meta_path.exists():
        return None
    return DatasetListItem.model_validate_json(meta_path.read_text())


def find_dataset_file(dataset_id: str) -> Path:
    matches = list(settings.datasets_dir.glob(f"{dataset_id}.*"))
    data_files = [p for p in matches if p.suffix.lower() in SUPPORTED_EXTENSIONS]
    if not data_files:
        raise FileNotFoundError(f"Dataset '{dataset_id}' not found")
    return data_files[0]


def load_dataframe(dataset_id: str) -> pd.DataFrame:
    return read_dataframe(find_dataset_file(dataset_id))


def get_dataset_profile(dataset_id: str) -> DatasetSummary:
    stored_path = find_dataset_file(dataset_id)
    df = read_dataframe(stored_path)

    meta = get_dataset_metadata(dataset_id)
    filename = meta.filename if meta else dataset_id

    return build_dataset_summary(dataset_id=dataset_id, filename=filename, df=df)


def save_derived_dataset(
    df: pd.DataFrame,
    parent_dataset_id: str,
    derived_by: str,
    filename_suffix: str,
) -> tuple[str, DatasetSummary]:
    """Persist a transformed dataframe (e.g. cleaning output) as a new
    dataset version, linked back to its parent for lineage/undo."""
    parent_meta = get_dataset_metadata(parent_dataset_id)
    parent_version = parent_meta.version if parent_meta else 1
    base_filename = parent_meta.filename if parent_meta else parent_dataset_id

    new_dataset_id = str(uuid.uuid4())
    stored_path = settings.datasets_dir / f"{new_dataset_id}.csv"
    write_dataframe_csv(df, stored_path)

    new_filename = f"{Path(base_filename).stem}_{filename_suffix}.csv"
    summary = build_dataset_summary(dataset_id=new_dataset_id, filename=new_filename, df=df)

    write_dataset_metadata(
        dataset_id=new_dataset_id,
        filename=new_filename,
        summary=summary,
        parent_dataset_id=parent_dataset_id,
        version=parent_version + 1,
        derived_by=derived_by,
    )
    return new_dataset_id, summary


def get_version_history(dataset_id: str) -> list[DatasetListItem]:
    """Walk backwards through parent_dataset_id links to build the full
    lineage chain for a dataset, oldest first — powers "Undo Cleaning"."""
    chain: list[DatasetListItem] = []
    current_id: str | None = dataset_id
    seen: set[str] = set()
    while current_id and current_id not in seen:
        seen.add(current_id)
        meta = get_dataset_metadata(current_id)
        if not meta:
            break
        chain.append(meta)
        current_id = meta.parent_dataset_id
    return list(reversed(chain))
