"""Real data-cleaning transformations: missing values, outliers, encoding,
scaling. Pure pandas/numpy/sklearn functions — no FastAPI or I/O here, so
they're independently testable and reusable from training/feature modules.

Every function returns (dataframe, list_of_log_strings) so the service
layer can build a human-readable audit trail of what actually happened.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import KNNImputer
from sklearn.preprocessing import (
    LabelEncoder,
    MinMaxScaler,
    OrdinalEncoder,
    PowerTransformer,
    RobustScaler,
    StandardScaler,
)

from app.schemas.cleaning import CleaningConfig, EncodingMethod, MissingValueStrategy, OutlierMethod, ScalingMethod


def _numeric_columns(df: pd.DataFrame, requested: list[str] | None) -> list[str]:
    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    if requested is None:
        return numeric
    return [c for c in requested if c in numeric]


def _categorical_columns(df: pd.DataFrame, requested: list[str] | None) -> list[str]:
    categorical = df.select_dtypes(exclude=[np.number]).columns.tolist()
    if requested is None:
        return categorical
    return [c for c in requested if c in categorical]


def handle_missing_values(df: pd.DataFrame, config: CleaningConfig) -> tuple[pd.DataFrame, list[str]]:
    strategy = config.missing_value_strategy
    logs: list[str] = []
    if strategy == MissingValueStrategy.none:
        return df, logs

    df = df.copy()

    if strategy == MissingValueStrategy.drop_rows:
        subset = config.missing_value_columns  # None = any column
        before = len(df)
        df = df.dropna(subset=subset)
        logs.append(f"Dropped {before - len(df)} rows with missing values" + (f" in {subset}" if subset else ""))
        return df, logs

    if strategy == MissingValueStrategy.drop_columns:
        if config.missing_value_columns:
            cols_to_drop = config.missing_value_columns
        else:
            missing_pct = df.isna().mean() * 100
            cols_to_drop = missing_pct[missing_pct > config.drop_columns_missing_threshold].index.tolist()
        df = df.drop(columns=cols_to_drop)
        logs.append(f"Dropped columns with too much missing data: {cols_to_drop or 'none'}")
        return df, logs

    if strategy == MissingValueStrategy.mean:
        cols = _numeric_columns(df, config.missing_value_columns)
        for c in cols:
            if df[c].isna().any():
                fill = df[c].mean()
                df[c] = df[c].fillna(fill)
                logs.append(f"Filled missing values in '{c}' with mean ({fill:.4f})")
        return df, logs

    if strategy == MissingValueStrategy.median:
        cols = _numeric_columns(df, config.missing_value_columns)
        for c in cols:
            if df[c].isna().any():
                fill = df[c].median()
                df[c] = df[c].fillna(fill)
                logs.append(f"Filled missing values in '{c}' with median ({fill:.4f})")
        return df, logs

    if strategy == MissingValueStrategy.mode:
        target_cols = config.missing_value_columns or df.columns.tolist()
        for c in target_cols:
            if df[c].isna().any() and not df[c].mode().empty:
                fill = df[c].mode().iloc[0]
                df[c] = df[c].fillna(fill)
                logs.append(f"Filled missing values in '{c}' with mode ({fill})")
        return df, logs

    if strategy == MissingValueStrategy.knn:
        cols = _numeric_columns(df, config.missing_value_columns)
        if cols:
            imputer = KNNImputer(n_neighbors=config.knn_neighbors)
            df[cols] = imputer.fit_transform(df[cols])
            logs.append(f"KNN-imputed {len(cols)} numeric columns (k={config.knn_neighbors}): {cols}")
        return df, logs

    return df, logs


def handle_outliers(df: pd.DataFrame, config: CleaningConfig) -> tuple[pd.DataFrame, int, list[str]]:
    method = config.outlier_method
    logs: list[str] = []
    if method == OutlierMethod.none:
        return df, 0, logs

    df = df.copy()
    cols = _numeric_columns(df, config.outlier_columns)
    if not cols:
        logs.append("No numeric columns available for outlier detection")
        return df, 0, logs

    outlier_mask = pd.Series(False, index=df.index)

    if method == OutlierMethod.zscore:
        for c in cols:
            col = df[c]
            std = col.std(ddof=0)
            if std == 0 or pd.isna(std):
                continue
            z = (col - col.mean()) / std
            outlier_mask |= z.abs() > config.zscore_threshold
        logs.append(f"Z-score outlier detection on {cols} (threshold={config.zscore_threshold})")

    elif method == OutlierMethod.iqr:
        for c in cols:
            col = df[c]
            q1, q3 = col.quantile(0.25), col.quantile(0.75)
            iqr = q3 - q1
            lower, upper = q1 - config.iqr_multiplier * iqr, q3 + config.iqr_multiplier * iqr
            outlier_mask |= (col < lower) | (col > upper)
        logs.append(f"IQR outlier detection on {cols} (multiplier={config.iqr_multiplier})")

    elif method == OutlierMethod.isolation_forest:
        clean_subset = df[cols].dropna()
        if len(clean_subset) >= 10:
            model = IsolationForest(
                contamination=config.isolation_forest_contamination, random_state=42
            )
            preds = model.fit_predict(clean_subset)
            outlier_mask.loc[clean_subset.index] = preds == -1
            logs.append(
                f"Isolation Forest outlier detection on {cols} "
                f"(contamination={config.isolation_forest_contamination})"
            )
        else:
            logs.append("Not enough complete rows for Isolation Forest — skipped")

    outlier_count = int(outlier_mask.sum())

    if config.outlier_action.value == "flag":
        df["is_outlier"] = outlier_mask
        logs.append(f"Flagged {outlier_count} outlier rows (kept in dataset, added 'is_outlier' column)")
        return df, outlier_count, logs

    df = df.loc[~outlier_mask]
    logs.append(f"Removed {outlier_count} outlier rows")
    return df, outlier_count, logs


def encode_categorical(df: pd.DataFrame, config: CleaningConfig) -> tuple[pd.DataFrame, list[str]]:
    method = config.encoding_method
    logs: list[str] = []
    if method == EncodingMethod.none:
        return df, logs

    df = df.copy()
    cols = _categorical_columns(df, config.encoding_columns)
    if not cols:
        logs.append("No categorical columns available for encoding")
        return df, logs

    if method == EncodingMethod.onehot:
        before_cols = df.shape[1]
        df = pd.get_dummies(df, columns=cols, dummy_na=False)
        logs.append(f"One-hot encoded {cols} ({df.shape[1] - before_cols + len(cols)} new columns)")
        return df, logs

    if method == EncodingMethod.label:
        # Build a fresh object-dtype column and reassign it whole, rather than
        # partial .loc writes — source columns may be pandas' newer "str"
        # extension dtype, which rejects int codes written into a slice.
        for c in cols:
            le = LabelEncoder()
            non_null = df[c].notna()
            codes = pd.Series([pd.NA] * len(df), index=df.index, dtype="object")
            codes[non_null] = le.fit_transform(df.loc[non_null, c].astype(str))
            df[c] = codes
        logs.append(f"Label-encoded {cols}")
        return df, logs

    if method == EncodingMethod.ordinal:
        encoder = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
        non_null_mask = df[cols].notna().all(axis=1)
        encoded_values = encoder.fit_transform(df.loc[non_null_mask, cols].astype(str))
        for i, c in enumerate(cols):
            new_col = pd.Series([pd.NA] * len(df), index=df.index, dtype="object")
            new_col[non_null_mask] = encoded_values[:, i]
            df[c] = new_col
        logs.append(f"Ordinal-encoded {cols}")
        return df, logs

    return df, logs


def scale_numeric(df: pd.DataFrame, config: CleaningConfig) -> tuple[pd.DataFrame, list[str]]:
    method = config.scaling_method
    logs: list[str] = []
    if method == ScalingMethod.none:
        return df, logs

    df = df.copy()
    cols = _numeric_columns(df, config.scaling_columns)
    if not cols:
        logs.append("No numeric columns available for scaling")
        return df, logs

    scaler_map = {
        ScalingMethod.standard: StandardScaler,
        ScalingMethod.robust: RobustScaler,
        ScalingMethod.minmax: MinMaxScaler,
        ScalingMethod.power: PowerTransformer,
    }
    scaler = scaler_map[method]()
    df[cols] = df[cols].astype("float64")  # scalers always output float; avoid int-column dtype clash
    non_null_mask = df[cols].notna().all(axis=1)
    if non_null_mask.any():
        df.loc[non_null_mask, cols] = scaler.fit_transform(df.loc[non_null_mask, cols])
    logs.append(f"Applied {method.value} scaling to {cols}")
    return df, logs


def run_cleaning_pipeline(df: pd.DataFrame, config: CleaningConfig) -> tuple[pd.DataFrame, int, list[str]]:
    """Runs missing-value handling, then outlier removal, then encoding,
    then scaling, in that fixed order (each step assumes the previous
    one already ran). Returns (cleaned_df, outliers_removed, step_logs)."""
    logs: list[str] = []

    df, missing_logs = handle_missing_values(df, config)
    logs.extend(missing_logs)

    df, outliers_removed, outlier_logs = handle_outliers(df, config)
    logs.extend(outlier_logs)

    df, encoding_logs = encode_categorical(df, config)
    logs.extend(encoding_logs)

    df, scaling_logs = scale_numeric(df, config)
    logs.extend(scaling_logs)

    if not logs:
        logs.append("No cleaning operations were configured (all strategies set to 'none')")

    return df, outliers_removed, logs
