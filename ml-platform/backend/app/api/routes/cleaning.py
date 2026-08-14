"""Data cleaning endpoints — Module 2, fully implemented.

POST /{dataset_id}/run applies missing-value handling, outlier removal,
encoding and scaling (in that order) and writes the result as a new,
versioned dataset — the original is never mutated, which is what makes
"Undo Cleaning" possible via GET /{dataset_id}/history.
"""
import logging

from fastapi import APIRouter, HTTPException

from app.schemas.cleaning import CleaningConfig, CleaningResult, VersionHistoryItem
from app.services import cleaning_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/cleaning", tags=["Cleaning"])


@router.post("/{dataset_id}/run", response_model=CleaningResult)
async def run_cleaning(dataset_id: str, config: CleaningConfig) -> CleaningResult:
    try:
        result = cleaning_service.run_cleaning(dataset_id, config)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("Cleaning pipeline failed for dataset %s", dataset_id)
        raise HTTPException(status_code=422, detail=f"Cleaning failed: {exc}") from exc

    logger.info(
        "Cleaned dataset %s -> %s (rows %s->%s, missing %s->%s)",
        dataset_id,
        result.dataset_id,
        result.rows_before,
        result.rows_after,
        result.missing_before,
        result.missing_after,
    )
    return result


@router.get("/{dataset_id}/history", response_model=list[VersionHistoryItem])
async def get_history(dataset_id: str) -> list[VersionHistoryItem]:
    """Full lineage chain for a dataset, oldest first — lets the frontend
    show version history and let the user jump back to any prior version."""
    history = cleaning_service.get_history(dataset_id)
    if not history:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found")
    return history
