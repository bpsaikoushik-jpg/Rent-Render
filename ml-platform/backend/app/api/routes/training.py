"""Model Training endpoints — scaffolded router, not yet implemented.

Wired into main.py and callable from the frontend today so the UI can be
built against a stable contract. Real logic lands in build step 5
(see README.md roadmap). Every endpoint here returns 501 with a clear TODO
instead of silently 404'ing, so the frontend can distinguish "not built yet"
from "wrong URL".
"""
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/training", tags=["Model Training"])

_NOT_IMPLEMENTED = (
    "Model training is not implemented yet. "
    "See README.md roadmap step 5."
)


@router.get("/{dataset_id}")
async def get_training_status(dataset_id: str):
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@router.post("/{dataset_id}/run")
async def run_training(dataset_id: str):
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)
