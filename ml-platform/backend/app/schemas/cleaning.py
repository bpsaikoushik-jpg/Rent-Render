"""Pydantic schemas for the data cleaning module."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.dataset import DatasetSummary


class MissingValueStrategy(str, Enum):
    none = "none"
    mean = "mean"
    median = "median"
    mode = "mode"
    knn = "knn"
    drop_rows = "drop_rows"
    drop_columns = "drop_columns"


class OutlierMethod(str, Enum):
    none = "none"
    zscore = "zscore"
    iqr = "iqr"
    isolation_forest = "isolation_forest"


class OutlierAction(str, Enum):
    remove = "remove"
    flag = "flag"


class EncodingMethod(str, Enum):
    none = "none"
    onehot = "onehot"
    label = "label"
    ordinal = "ordinal"


class ScalingMethod(str, Enum):
    none = "none"
    standard = "standard"
    robust = "robust"
    minmax = "minmax"
    power = "power"


class CleaningConfig(BaseModel):
    # Missing values
    missing_value_strategy: MissingValueStrategy = MissingValueStrategy.none
    missing_value_columns: Optional[list[str]] = Field(
        default=None, description="Columns to apply the strategy to; None = all applicable columns"
    )
    knn_neighbors: int = Field(default=5, ge=1, le=50)
    drop_columns_missing_threshold: float = Field(
        default=50.0, ge=0, le=100, description="Used by drop_columns when no explicit columns given"
    )

    # Outliers
    outlier_method: OutlierMethod = OutlierMethod.none
    outlier_columns: Optional[list[str]] = None
    outlier_action: OutlierAction = OutlierAction.remove
    zscore_threshold: float = Field(default=3.0, gt=0)
    iqr_multiplier: float = Field(default=1.5, gt=0)
    isolation_forest_contamination: float = Field(default=0.05, gt=0, lt=0.5)

    # Encoding
    encoding_method: EncodingMethod = EncodingMethod.none
    encoding_columns: Optional[list[str]] = None

    # Scaling
    scaling_method: ScalingMethod = ScalingMethod.none
    scaling_columns: Optional[list[str]] = None


class CleaningStepLog(BaseModel):
    step: str
    detail: str


class CleaningResult(BaseModel):
    dataset_id: str
    parent_dataset_id: str
    version: int
    rows_before: int
    rows_after: int
    columns_before: int
    columns_after: int
    missing_before: int
    missing_after: int
    outliers_removed: int
    steps: list[CleaningStepLog]
    summary: DatasetSummary


class VersionHistoryItem(BaseModel):
    dataset_id: str
    filename: str
    version: int
    derived_by: Optional[str] = None
    uploaded_at: str
