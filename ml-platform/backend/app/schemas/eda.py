"""Pydantic schemas for the EDA module."""
from typing import Optional

from pydantic import BaseModel


class HistogramData(BaseModel):
    column: str
    bin_edges: list[float]
    counts: list[int]
    skewness: float


class BoxPlotData(BaseModel):
    column: str
    min: float
    q1: float
    median: float
    q3: float
    max: float
    outlier_count: int


class CountPlotData(BaseModel):
    column: str
    categories: list[str]
    counts: list[int]
    other_count: int = 0  # rows collapsed into "Other" beyond top_n categories


class CorrelationMatrix(BaseModel):
    columns: list[str]
    matrix: list[list[float]]


class ScatterPair(BaseModel):
    x_column: str
    y_column: str
    correlation: float
    points: list[list[float]]  # [[x, y], ...] sampled


class MissingHeatmap(BaseModel):
    columns: list[str]
    missing_pct: list[float]


class Observation(BaseModel):
    category: str  # correlation | skew | missing | imbalance | quality
    text: str
    severity: str = "info"  # info | warning


class EDAResult(BaseModel):
    dataset_id: str
    histograms: list[HistogramData]
    box_plots: list[BoxPlotData]
    count_plots: list[CountPlotData]
    correlation: Optional[CorrelationMatrix] = None
    scatter_pairs: list[ScatterPair]
    missing_heatmap: MissingHeatmap
    observations: list[Observation]
    truncated_numeric: bool = False
    truncated_categorical: bool = False
