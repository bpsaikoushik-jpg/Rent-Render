"""Dataset upload, listing and profiling endpoints. Fully implemented (Module 1)."""
import logging

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import get_settings
from app.schemas.dataset import DatasetListItem, DatasetSummary
from app.services import dataset_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/datasets", tags=["Datasets"])
settings = get_settings()


@router.post("/upload", response_model=DatasetSummary, status_code=201)
async def upload_dataset(file: UploadFile = File(...)) -> DatasetSummary:
    """Upload a CSV/XLSX/XLS file and receive full automatic profiling."""
    content = await file.read()
    size_mb = len(content) / (1024 ** 2)
    if size_mb > settings.max_upload_size_mb:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_mb:.1f}MB). Limit is {settings.max_upload_size_mb}MB.",
        )
    try:
        summary = dataset_service.save_and_profile_dataset(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - surfaced to client, logged for us
        logger.exception("Failed to profile uploaded dataset")
        raise HTTPException(status_code=422, detail=f"Could not parse file: {exc}") from exc

    logger.info("Profiled dataset %s (%s rows, %s cols)", summary.dataset_id, summary.rows, summary.columns)
    return summary


@router.get("", response_model=list[DatasetListItem])
async def list_datasets() -> list[DatasetListItem]:
    """List all previously uploaded datasets (Recently Opened Datasets)."""
    return dataset_service.list_datasets()


@router.get("/{dataset_id}", response_model=DatasetSummary)
async def get_dataset(dataset_id: str) -> DatasetSummary:
    """Re-fetch full profile for a dataset already on disk."""
    try:
        return dataset_service.get_dataset_profile(dataset_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
