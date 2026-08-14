"""Orchestrates the cleaning pipeline: load dataset -> transform ->
persist as a new versioned dataset -> return before/after stats."""
from app.schemas.cleaning import CleaningConfig, CleaningResult, CleaningStepLog, VersionHistoryItem
from app.ml.cleaning import run_cleaning_pipeline
from app.services import dataset_service


def run_cleaning(dataset_id: str, config: CleaningConfig) -> CleaningResult:
    df_before = dataset_service.load_dataframe(dataset_id)

    rows_before = int(df_before.shape[0])
    columns_before = int(df_before.shape[1])
    missing_before = int(df_before.isna().sum().sum())

    df_after, outliers_removed, steps = run_cleaning_pipeline(df_before, config)

    new_dataset_id, summary = dataset_service.save_derived_dataset(
        df_after,
        parent_dataset_id=dataset_id,
        derived_by="cleaning",
        filename_suffix="cleaned",
    )

    meta = dataset_service.get_dataset_metadata(new_dataset_id)

    return CleaningResult(
        dataset_id=new_dataset_id,
        parent_dataset_id=dataset_id,
        version=meta.version if meta else 1,
        rows_before=rows_before,
        rows_after=int(df_after.shape[0]),
        columns_before=columns_before,
        columns_after=int(df_after.shape[1]),
        missing_before=missing_before,
        missing_after=int(df_after.isna().sum().sum()),
        outliers_removed=outliers_removed,
        steps=[CleaningStepLog(step=f"step_{i+1}", detail=d) for i, d in enumerate(steps)],
        summary=summary,
    )


def get_history(dataset_id: str) -> list[VersionHistoryItem]:
    chain = dataset_service.get_version_history(dataset_id)
    return [
        VersionHistoryItem(
            dataset_id=item.dataset_id,
            filename=item.filename,
            version=item.version,
            derived_by=item.derived_by,
            uploaded_at=item.uploaded_at,
        )
        for item in chain
    ]
