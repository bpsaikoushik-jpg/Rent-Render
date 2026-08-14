"""Automatic dataset profiling: types, missingness, quality score,
target/task suggestion. This is real logic (not a stub) — Module 1.
"""
import numpy as np
import pandas as pd

from app.schemas.dataset import ColumnProfile, DatasetSummary

# Heuristic thresholds used across the profiler
CATEGORICAL_UNIQUE_RATIO_THRESHOLD = 0.05
CATEGORICAL_MAX_UNIQUE = 50
TARGET_NAME_HINTS = (
    "target",
    "label",
    "class",
    "outcome",
    "y",
    "price",
    "sales",
    "churn",
    "score",
)


def infer_column_type(series: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        unique_ratio = series.nunique(dropna=True) / max(len(series), 1)
        if unique_ratio < CATEGORICAL_UNIQUE_RATIO_THRESHOLD and series.nunique() <= CATEGORICAL_MAX_UNIQUE:
            return "categorical"
        return "numeric"
    # Try datetime parse on object columns before falling back to categorical/text
    if series.dtype == object:
        parsed = pd.to_datetime(series, errors="coerce", format="mixed")
        if parsed.notna().mean() > 0.9:
            return "datetime"
        if series.nunique(dropna=True) <= CATEGORICAL_MAX_UNIQUE:
            return "categorical"
        return "text"
    return "text"


def _quality_score(df: pd.DataFrame, missing_pct: float, duplicate_rows: int) -> float:
    """0-100 heuristic score: penalize missingness, duplicates and
    high-cardinality-only columns; reward a reasonable row/column ratio."""
    score = 100.0
    score -= min(missing_pct * 0.6, 40)
    dup_pct = (duplicate_rows / max(len(df), 1)) * 100
    score -= min(dup_pct * 0.5, 20)
    if len(df) < 50:
        score -= 15
    constant_cols = sum(df[c].nunique(dropna=True) <= 1 for c in df.columns)
    score -= min(constant_cols * 5, 20)
    return round(max(min(score, 100.0), 0.0), 1)


def _suggest_target_and_task(df: pd.DataFrame, column_types: dict[str, str]) -> tuple[str | None, str | None]:
    columns_lower = {c.lower(): c for c in df.columns}

    # 1. Name-based hint
    for hint in TARGET_NAME_HINTS:
        for lower_name, original_name in columns_lower.items():
            if hint == lower_name or lower_name.endswith(f"_{hint}"):
                col_type = column_types[original_name]
                task = "classification" if col_type in ("categorical", "boolean") else "regression"
                return original_name, task

    # 2. Fallback: last low-cardinality categorical/boolean column -> classification
    for col in reversed(df.columns):
        if column_types[col] in ("categorical", "boolean") and 2 <= df[col].nunique(dropna=True) <= 20:
            return col, "classification"

    # 3. Fallback: last numeric column -> regression
    numeric_cols = [c for c in df.columns if column_types[c] == "numeric"]
    if numeric_cols:
        return numeric_cols[-1], "regression"

    # 4. No usable target -> clustering candidate
    return None, "clustering" if numeric_cols or df.shape[1] > 1 else None


def build_dataset_summary(dataset_id: str, filename: str, df: pd.DataFrame) -> DatasetSummary:
    column_types = {col: infer_column_type(df[col]) for col in df.columns}

    profiles: list[ColumnProfile] = []
    for col in df.columns:
        series = df[col]
        missing_count = int(series.isna().sum())
        profiles.append(
            ColumnProfile(
                name=col,
                dtype=str(series.dtype),
                inferred_type=column_types[col],
                missing_count=missing_count,
                missing_pct=round((missing_count / max(len(series), 1)) * 100, 2),
                unique_count=int(series.nunique(dropna=True)),
                example_values=[str(v) for v in series.dropna().unique()[:5]],
            )
        )

    total_missing = int(df.isna().sum().sum())
    missing_pct_overall = round((total_missing / max(df.size, 1)) * 100, 2)
    duplicate_rows = int(df.duplicated().sum())

    numeric_features = [c for c, t in column_types.items() if t == "numeric"]
    categorical_features = [c for c, t in column_types.items() if t in ("categorical", "boolean")]
    datetime_features = [c for c, t in column_types.items() if t == "datetime"]

    suggested_target, suggested_task = _suggest_target_and_task(df, column_types)
    quality_score = _quality_score(df, missing_pct_overall, duplicate_rows)

    preview_df = df.head(10).replace({np.nan: None})

    return DatasetSummary(
        dataset_id=dataset_id,
        filename=filename,
        rows=int(df.shape[0]),
        columns=int(df.shape[1]),
        memory_usage_mb=round(df.memory_usage(deep=True).sum() / (1024 ** 2), 3),
        duplicate_rows=duplicate_rows,
        total_missing_values=total_missing,
        missing_pct_overall=missing_pct_overall,
        numeric_features=numeric_features,
        categorical_features=categorical_features,
        datetime_features=datetime_features,
        suggested_target=suggested_target,
        suggested_task=suggested_task,
        quality_score=quality_score,
        column_profiles=profiles,
        preview=preview_df.to_dict(orient="records"),
    )
