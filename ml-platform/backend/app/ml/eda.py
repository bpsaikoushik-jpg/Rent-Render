"""Automatic EDA: chart data computation + auto-generated text observations.

Design choice: instead of rendering static matplotlib/plotly images server-side,
these functions return structured numeric data (bin edges, box stats, correlation
matrices, sampled scatter points) that the React frontend renders with Recharts.
This keeps charts genuinely interactive (zoom, hover, tooltips) rather than
flat images, and avoids managing a charts/ file cache for a webapp.
"""
import numpy as np
import pandas as pd

from app.schemas.eda import (
    BoxPlotData,
    CorrelationMatrix,
    CountPlotData,
    HistogramData,
    MissingHeatmap,
    Observation,
    ScatterPair,
)

MAX_NUMERIC_COLUMNS = 15
MAX_CATEGORICAL_COLUMNS = 10
MAX_CATEGORICAL_CARDINALITY = 30
TOP_N_CATEGORIES = 8
MAX_SCATTER_PAIRS = 4
MAX_SCATTER_POINTS = 400
HISTOGRAM_BINS = 20
STRONG_CORR_THRESHOLD = 0.5
SKEW_THRESHOLD = 1.0
IMBALANCE_THRESHOLD = 0.7
HIGH_MISSING_THRESHOLD = 20.0


def compute_histogram(series: pd.Series, column: str) -> HistogramData | None:
    clean = series.dropna()
    if clean.empty or clean.nunique() < 2:
        return None
    counts, edges = np.histogram(clean, bins=HISTOGRAM_BINS)
    skewness = float(clean.skew())
    return HistogramData(
        column=column,
        bin_edges=[round(float(e), 4) for e in edges],
        counts=[int(c) for c in counts],
        skewness=round(skewness, 3),
    )


def compute_boxplot(series: pd.Series, column: str) -> BoxPlotData | None:
    clean = series.dropna()
    if clean.empty:
        return None
    q1, median, q3 = clean.quantile([0.25, 0.5, 0.75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outlier_count = int(((clean < lower) | (clean > upper)).sum())
    return BoxPlotData(
        column=column,
        min=round(float(clean.min()), 4),
        q1=round(float(q1), 4),
        median=round(float(median), 4),
        q3=round(float(q3), 4),
        max=round(float(clean.max()), 4),
        outlier_count=outlier_count,
    )


def compute_count_plot(series: pd.Series, column: str) -> CountPlotData | None:
    clean = series.dropna()
    if clean.empty:
        return None
    value_counts = clean.value_counts()
    top = value_counts.head(TOP_N_CATEGORIES)
    other_count = int(value_counts.iloc[TOP_N_CATEGORIES:].sum())
    return CountPlotData(
        column=column,
        categories=[str(c) for c in top.index],
        counts=[int(c) for c in top.values],
        other_count=other_count,
    )


def compute_correlation_matrix(df: pd.DataFrame, numeric_cols: list[str]) -> CorrelationMatrix | None:
    if len(numeric_cols) < 2:
        return None
    corr = df[numeric_cols].corr(numeric_only=True).round(3)
    corr = corr.fillna(0)
    return CorrelationMatrix(
        columns=numeric_cols,
        matrix=[[float(v) for v in row] for row in corr.values],
    )


def compute_scatter_pairs(df: pd.DataFrame, numeric_cols: list[str]) -> list[ScatterPair]:
    if len(numeric_cols) < 2:
        return []
    corr = df[numeric_cols].corr(numeric_only=True).abs()
    pairs: list[tuple[str, str, float]] = []
    seen = set()
    for c1 in numeric_cols:
        for c2 in numeric_cols:
            if c1 == c2 or (c2, c1) in seen:
                continue
            seen.add((c1, c2))
            val = corr.loc[c1, c2]
            if pd.notna(val):
                pairs.append((c1, c2, float(val)))
    pairs.sort(key=lambda p: p[2], reverse=True)
    top_pairs = pairs[:MAX_SCATTER_PAIRS]

    results: list[ScatterPair] = []
    for c1, c2, corr_val in top_pairs:
        subset = df[[c1, c2]].dropna()
        if len(subset) > MAX_SCATTER_POINTS:
            subset = subset.sample(MAX_SCATTER_POINTS, random_state=42)
        real_corr = float(df[[c1, c2]].corr(numeric_only=True).iloc[0, 1])
        results.append(
            ScatterPair(
                x_column=c1,
                y_column=c2,
                correlation=round(real_corr, 3),
                points=[[round(float(x), 4), round(float(y), 4)] for x, y in subset.values],
            )
        )
    return results


def compute_missing_heatmap(df: pd.DataFrame) -> MissingHeatmap:
    missing_pct = (df.isna().mean() * 100).round(2)
    return MissingHeatmap(
        columns=df.columns.tolist(),
        missing_pct=[float(v) for v in missing_pct.values],
    )


def generate_observations(
    df: pd.DataFrame,
    numeric_cols: list[str],
    categorical_cols: list[str],
    correlation: CorrelationMatrix | None,
) -> list[Observation]:
    observations: list[Observation] = []

    # Correlation-based observations
    if correlation:
        seen = set()
        for i, c1 in enumerate(correlation.columns):
            for j, c2 in enumerate(correlation.columns):
                if i >= j or (c2, c1) in seen:
                    continue
                seen.add((c1, c2))
                r = correlation.matrix[i][j]
                if abs(r) >= STRONG_CORR_THRESHOLD:
                    direction = "positive" if r > 0 else "negative"
                    observations.append(
                        Observation(
                            category="correlation",
                            text=f"'{c1}' has a strong {direction} correlation with '{c2}' (r={r:.2f})",
                        )
                    )

    # Skewness observations
    for col in numeric_cols:
        clean = df[col].dropna()
        if len(clean) < 5 or clean.nunique() < 2:
            continue
        skew = float(clean.skew())
        if skew > SKEW_THRESHOLD:
            observations.append(
                Observation(category="skew", text=f"'{col}' distribution is right-skewed (skew={skew:.2f})")
            )
        elif skew < -SKEW_THRESHOLD:
            observations.append(
                Observation(category="skew", text=f"'{col}' distribution is left-skewed (skew={skew:.2f})")
            )

    # Imbalance observations for categorical columns
    for col in categorical_cols:
        clean = df[col].dropna()
        if clean.empty:
            continue
        top_ratio = clean.value_counts(normalize=True).iloc[0]
        if top_ratio >= IMBALANCE_THRESHOLD:
            top_value = clean.value_counts().index[0]
            observations.append(
                Observation(
                    category="imbalance",
                    text=f"'{col}' is heavily imbalanced — '{top_value}' accounts for {top_ratio * 100:.0f}% of values",
                    severity="warning",
                )
            )

    # Missing-value observations
    missing_pct = df.isna().mean() * 100
    high_missing = missing_pct[missing_pct >= HIGH_MISSING_THRESHOLD].sort_values(ascending=False)
    for col, pct in high_missing.items():
        observations.append(
            Observation(
                category="missing",
                text=f"'{col}' has significant missing data ({pct:.0f}%)",
                severity="warning",
            )
        )

    if not observations:
        observations.append(
            Observation(category="quality", text="No strong correlations, skew, imbalance or missing-data issues detected")
        )

    return observations
