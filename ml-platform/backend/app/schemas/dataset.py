"""Pydantic schemas for the dataset ingestion & profiling module."""
from typing import Optional

from pydantic import BaseModel, Field


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    inferred_type: str  # numeric | categorical | datetime | text | boolean
    missing_count: int
    missing_pct: float
    unique_count: int
    example_values: list[str]


class DatasetSummary(BaseModel):
    dataset_id: str
    filename: str
    rows: int
    columns: int
    memory_usage_mb: float
    duplicate_rows: int
    total_missing_values: int
    missing_pct_overall: float
    numeric_features: list[str]
    categorical_features: list[str]
    datetime_features: list[str]
    suggested_target: Optional[str] = None
    suggested_task: Optional[str] = None  # classification | regression | clustering
    quality_score: float = Field(..., ge=0, le=100)
    column_profiles: list[ColumnProfile]
    preview: list[dict]


class DatasetListItem(BaseModel):
    dataset_id: str
    filename: str
    rows: int
    columns: int
    uploaded_at: str
    # Lineage: set when this dataset is a derived version (e.g. output of
    # the cleaning module) rather than a raw upload. Powers "Recently
    # opened", dataset versioning and undo in the frontend.
    parent_dataset_id: Optional[str] = None
    version: int = 1
    derived_by: Optional[str] = None  # e.g. "cleaning"
