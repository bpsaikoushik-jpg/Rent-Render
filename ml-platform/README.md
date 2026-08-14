# ML Platform

A self-serve, no-code machine learning platform: upload a dataset, get automatic
profiling, cleaning, EDA, feature engineering, model training/comparison,
explainability, prediction and PDF reporting — all through a GUI.

## Status: Modules 1–3 complete

- **Module 1 — Dataset ingestion**: upload CSV/XLSX/XLS, get automatic profiling
  (types, missing values, quality score, target/task suggestion, column stats).
- **Module 2 — Data cleaning**: missing-value handling (mean/median/mode/KNN/drop),
  outlier detection (Z-score/IQR/Isolation Forest), encoding (one-hot/label/ordinal),
  scaling (Standard/Robust/MinMax/Power). Cleaning never mutates the original file —
  it writes a new **versioned** dataset and links it back to its parent, so
  "Undo Cleaning" is just picking an earlier version from the history chain
  (`GET /cleaning/{dataset_id}/history`).
- **Module 3 — EDA**: histograms, box plots, categorical count plots, correlation
  matrix (rendered as a heatmap), scatter plots for the strongest-correlated
  numeric pairs, and a missing-value heatmap — plus auto-generated text
  observations (correlation strength, skew direction, class imbalance, missing
  data) in the style of "square_feet distribution is right-skewed". Charts are
  computed as structured data server-side and rendered interactively with
  Recharts on the frontend, rather than shipped as static images.

Every other module (feature engineering, training, explainability, prediction,
reports) is scaffolded as a real FastAPI router + a real React page wired to the
API client, but returns a `501 Not Implemented` with a clear TODO until we build
that module next — listed under "Roadmap" below so nothing is silently skipped.

## Run it

```bash
docker compose up --build
```

- Backend: http://localhost:8000 (docs at /docs)
- Frontend: http://localhost:5173

## Folder structure

```
backend/
  app/
    main.py              FastAPI app entrypoint
    core/                config, logging
    api/routes/          one router per module (datasets, cleaning, eda, ...)
    schemas/             pydantic request/response models
    services/            business logic, called by routers
    ml/                  ML pipeline code (profiling, cleaning, training, ...)
  datasets/               uploaded raw datasets
  saved_models/           trained model artifacts (.joblib/.pkl)
  reports/                generated PDF reports
  charts/                 exported chart images
  exports/                exported metrics/predictions
  logs/                   application logs

frontend/
  src/
    api/                 typed API client
    components/
      layout/             Sidebar, Topbar, page shell
      ui/                 reusable primitives (Card, Button, StatBadge)
    pages/                one page per module
```

## Roadmap (build order for subsequent modules)

1. ✅ Project scaffold + Dataset upload & profiling
2. ✅ Data cleaning module (missing values, outliers, encoding, scaling, versioning/undo)
3. ✅ EDA module (auto charts + auto-generated observations)
4. Feature engineering (polynomial, selection, PCA)
5. Task auto-detection + model training (classification/regression/clustering)
6. Model comparison leaderboard + hyperparameter tuning
7. Explainability (SHAP, LIME, PDP, confusion matrix, ROC)
8. Prediction page
9. Model export + PDF report generator
10. Extras: versioning, undo, history, theming, search
