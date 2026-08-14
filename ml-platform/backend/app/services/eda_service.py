"""Orchestrates the EDA module: load dataset -> compute all chart data ->
generate text observations -> return one combined payload."""
from app.ml import eda as eda_ml
from app.ml.profiling import infer_column_type
from app.schemas.eda import EDAResult
from app.services import dataset_service


def run_eda(dataset_id: str) -> EDAResult:
    df = dataset_service.load_dataframe(dataset_id)

    column_types = {col: infer_column_type(df[col]) for col in df.columns}
    numeric_cols = [c for c, t in column_types.items() if t == "numeric"]
    categorical_cols = [
        c
        for c, t in column_types.items()
        if t in ("categorical", "boolean") and df[c].nunique(dropna=True) <= eda_ml.MAX_CATEGORICAL_CARDINALITY
    ]

    truncated_numeric = len(numeric_cols) > eda_ml.MAX_NUMERIC_COLUMNS
    truncated_categorical = len(categorical_cols) > eda_ml.MAX_CATEGORICAL_COLUMNS
    numeric_cols = numeric_cols[: eda_ml.MAX_NUMERIC_COLUMNS]
    categorical_cols = categorical_cols[: eda_ml.MAX_CATEGORICAL_COLUMNS]

    histograms = [h for c in numeric_cols if (h := eda_ml.compute_histogram(df[c], c)) is not None]
    box_plots = [b for c in numeric_cols if (b := eda_ml.compute_boxplot(df[c], c)) is not None]
    count_plots = [cp for c in categorical_cols if (cp := eda_ml.compute_count_plot(df[c], c)) is not None]
    correlation = eda_ml.compute_correlation_matrix(df, numeric_cols)
    scatter_pairs = eda_ml.compute_scatter_pairs(df, numeric_cols)
    missing_heatmap = eda_ml.compute_missing_heatmap(df)
    observations = eda_ml.generate_observations(df, numeric_cols, categorical_cols, correlation)

    return EDAResult(
        dataset_id=dataset_id,
        histograms=histograms,
        box_plots=box_plots,
        count_plots=count_plots,
        correlation=correlation,
        scatter_pairs=scatter_pairs,
        missing_heatmap=missing_heatmap,
        observations=observations,
        truncated_numeric=truncated_numeric,
        truncated_categorical=truncated_categorical,
    )
