"""Feature Engineering endpoints — scaffolded router, not yet implemented.

Wired into main.py and callable from the frontend today so the UI can be
built against a stable contract. Real logic lands in build step 4
(see README.md roadmap). Every endpoint here returns 501 with a clear TODO
instead of silently 404'ing, so the frontend can distinguish "not built yet"
from "wrong URL".
"""
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/features", tags=["Feature Engineering"])

_NOT_IMPLEMENTED = (
    "Feature engineering is not implemented yet. "
    "See README.md roadmap step 4."
)


@router.get("/{dataset_id}")
async def get_features_status(dataset_id: str):
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.post("/{dataset_id}/run")
async def run_features(dataset_id: str):
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)
