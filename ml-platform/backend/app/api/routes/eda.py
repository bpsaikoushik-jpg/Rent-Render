"""EDA endpoints — Module 3, fully implemented.

Returns structured chart data (histograms, box plots, correlation matrix,
scatter samples, missing-value heatmap) plus auto-generated text
observations. The frontend renders these with Recharts for real
interactivity rather than displaying static chart images.
"""
import logging

from fastapi import APIRouter, HTTPException

from app.schemas.eda import EDAResult
from app.services import eda_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/eda", tags=["EDA"])


@router.post("/{dataset_id}/run", response_model=EDAResult)
async def run_eda(dataset_id: str) -> EDAResult:
    try:
        result = eda_service.run_eda(dataset_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("EDA failed for dataset %s", dataset_id)
        raise HTTPException(status_code=422, detail=f"EDA failed: {exc}") from exc

    logger.info(
        "EDA for dataset %s: %s histograms, %s count plots, %s observations",
        dataset_id,
        len(result.histograms),
        len(result.count_plots),
        len(result.observations),
    )
    return result
