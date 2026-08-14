import { useEffect, useMemo, useState } from "react";
import { Sparkles, ArrowRight, History } from "lucide-react";
import Card from "../components/ui/Card.jsx";
import Button from "../components/ui/Button.jsx";
import StatBadge from "../components/ui/StatBadge.jsx";
import { datasetsApi, cleaningApi } from "../api/client.js";

const MISSING_STRATEGIES = [
  { value: "none", label: "Leave as-is" },
  { value: "mean", label: "Mean (numeric)" },
  { value: "median", label: "Median (numeric)" },
  { value: "mode", label: "Mode (any type)" },
  { value: "knn", label: "KNN imputation (numeric)" },
  { value: "drop_rows", label: "Drop rows with missing values" },
  { value: "drop_columns", label: "Drop columns with too much missing data" },
];

const OUTLIER_METHODS = [
  { value: "none", label: "Skip outlier detection" },
  { value: "zscore", label: "Z-score" },
  { value: "iqr", label: "IQR" },
  { value: "isolation_forest", label: "Isolation Forest" },
];

const ENCODING_METHODS = [
  { value: "none", label: "Skip encoding" },
  { value: "onehot", label: "One-hot" },
  { value: "label", label: "Label encoder" },
  { value: "ordinal", label: "Ordinal encoder" },
];

const SCALING_METHODS = [
  { value: "none", label: "Skip scaling" },
  { value: "standard", label: "StandardScaler" },
  { value: "robust", label: "RobustScaler" },
  { value: "minmax", label: "MinMaxScaler" },
  { value: "power", label: "PowerTransformer" },
];

function Select({ label, value, onChange, options }) {
  return (
    <label className="block">
      <span className="text-xs text-ink-500 font-mono uppercase tracking-wide">{label}</span>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="mt-1 w-full bg-base-800 border border-base-700 rounded-lg px-3 py-2 text-sm text-ink-100 outline-none focus:border-signal/50"
      >
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function ColumnPicker({ label, allColumns, selected, onChange }) {
  const toggle = (col) => {
    if (selected.includes(col)) onChange(selected.filter((c) => c !== col));
    else onChange([...selected, col]);
  };
  return (
    <div>
      <div className="flex items-center justify-between mb-1.5">
        <span className="text-xs text-ink-500 font-mono uppercase tracking-wide">{label}</span>
        <button
          type="button"
          onClick={() => onChange(selected.length === allColumns.length ? [] : allColumns)}
          className="text-[11px] text-signal hover:underline"
        >
          {selected.length === allColumns.length ? "Clear" : "Select all"}
        </button>
      </div>
      <div className="flex flex-wrap gap-1.5 max-h-28 overflow-y-auto">
        {allColumns.length === 0 && <span className="text-xs text-ink-500">none available</span>}
        {allColumns.map((c) => (
          <button
            type="button"
            key={c}
            onClick={() => toggle(c)}
            className={`text-xs px-2 py-1 rounded border transition-colors ${
              selected.includes(c)
                ? "bg-signal-soft border-signal/50 text-signal"
                : "bg-base-800 border-base-700 text-ink-300 hover:border-base-600"
            }`}
          >
            {c}
          </button>
        ))}
      </div>
      <p className="text-[11px] text-ink-500 mt-1">Empty selection = apply to all applicable columns</p>
    </div>
  );
}

export default function Cleaning() {
  const [datasets, setDatasets] = useState([]);
  const [datasetId, setDatasetId] = useState("");
  const [profile, setProfile] = useState(null);
  const [loadingProfile, setLoadingProfile] = useState(false);
  const [error, setError] = useState(null);
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  const [missingStrategy, setMissingStrategy] = useState("none");
  const [outlierMethod, setOutlierMethod] = useState("none");
  const [outlierColumns, setOutlierColumns] = useState([]);
  const [encodingMethod, setEncodingMethod] = useState("none");
  const [encodingColumns, setEncodingColumns] = useState([]);
  const [scalingMethod, setScalingMethod] = useState("none");
  const [scalingColumns, setScalingColumns] = useState([]);

  useEffect(() => {
    datasetsApi.list().then(setDatasets).catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    if (!datasetId) {
      setProfile(null);
      return;
    }
    setLoadingProfile(true);
    setResult(null);
    setError(null);
    datasetsApi
      .get(datasetId)
      .then(setProfile)
      .catch((err) => setError(err.message))
      .finally(() => setLoadingProfile(false));
  }, [datasetId]);

  const numericColumns = useMemo(() => profile?.numeric_features ?? [], [profile]);
  const categoricalColumns = useMemo(() => profile?.categorical_features ?? [], [profile]);

  const runCleaning = async () => {
    setRunning(true);
    setError(null);
    setResult(null);
    try {
      const config = {
        missing_value_strategy: missingStrategy,
        outlier_method: outlierMethod,
        outlier_columns: outlierColumns.length ? outlierColumns : null,
        encoding_method: encodingMethod,
        encoding_columns: encodingColumns.length ? encodingColumns : null,
        scaling_method: scalingMethod,
        scaling_columns: scalingColumns.length ? scalingColumns : null,
      };
      const res = await cleaningApi.run(datasetId, config);
      setResult(res);
      const hist = await cleaningApi.history(res.dataset_id);
      setHistory(hist);
      const updatedList = await datasetsApi.list();
      setDatasets(updatedList);
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6 max-w-5xl">
      <Card title="1. Choose a dataset" subtitle="Pick any previously uploaded dataset or a prior cleaned version">
        <select
          value={datasetId}
          onChange={(e) => setDatasetId(e.target.value)}
          className="w-full bg-base-800 border border-base-700 rounded-lg px-3 py-2 text-sm text-ink-100 outline-none focus:border-signal/50"
        >
          <option value="">Select a dataset...</option>
          {datasets.map((d) => (
            <option key={d.dataset_id} value={d.dataset_id}>
              {d.filename} {d.version > 1 ? `(v${d.version})` : ""} — {d.rows.toLocaleString()} rows
            </option>
          ))}
        </select>
        {datasets.length === 0 && (
          <p className="text-xs text-ink-500 mt-2">
            No datasets yet — upload one on the Dataset page first.
          </p>
        )}
      </Card>

      {loadingProfile && <p className="text-sm text-ink-500">Loading dataset profile...</p>}

      {profile && !loadingProfile && (
        <>
          <Card
            title="2. Configure cleaning"
            subtitle={`${profile.rows.toLocaleString()} rows · ${profile.total_missing_values} missing values · quality ${profile.quality_score}/100`}
          >
            <div className="grid grid-cols-2 gap-6">
              <div className="space-y-3">
                <Select
                  label="Missing values"
                  value={missingStrategy}
                  onChange={setMissingStrategy}
                  options={MISSING_STRATEGIES}
                />
                <Select
                  label="Outlier detection"
                  value={outlierMethod}
                  onChange={setOutlierMethod}
                  options={OUTLIER_METHODS}
                />
                {outlierMethod !== "none" && (
                  <ColumnPicker
                    label="Outlier columns (numeric)"
                    allColumns={numericColumns}
                    selected={outlierColumns}
                    onChange={setOutlierColumns}
                  />
                )}
              </div>
              <div className="space-y-3">
                <Select
                  label="Encoding"
                  value={encodingMethod}
                  onChange={setEncodingMethod}
                  options={ENCODING_METHODS}
                />
                {encodingMethod !== "none" && (
                  <ColumnPicker
                    label="Encoding columns (categorical)"
                    allColumns={categoricalColumns}
                    selected={encodingColumns}
                    onChange={setEncodingColumns}
                  />
                )}
                <Select
                  label="Scaling"
                  value={scalingMethod}
                  onChange={setScalingMethod}
                  options={SCALING_METHODS}
                />
                {scalingMethod !== "none" && (
                  <ColumnPicker
                    label="Scaling columns (numeric)"
                    allColumns={numericColumns}
                    selected={scalingColumns}
                    onChange={setScalingColumns}
                  />
                )}
              </div>
            </div>

            <div className="flex justify-end mt-5">
              <Button onClick={runCleaning} disabled={running}>
                <span className="flex items-center gap-2">
                  <Sparkles size={16} /> {running ? "Cleaning..." : "Run cleaning pipeline"}
                </span>
              </Button>
            </div>
          </Card>

          {error && (
            <div className="text-sm text-bad bg-bad/10 border border-bad/30 rounded-lg px-3 py-2">
              {error}
            </div>
          )}

          {result && (
            <>
              <Card title="Result" subtitle={`New dataset version created (v${result.version}) — original left untouched`}>
                <div className="grid grid-cols-4 gap-3 mb-4">
                  <StatBadge label="Rows" value={`${result.rows_before.toLocaleString()} → ${result.rows_after.toLocaleString()}`} />
                  <StatBadge label="Columns" value={`${result.columns_before} → ${result.columns_after}`} />
                  <StatBadge
                    label="Missing values"
                    value={`${result.missing_before} → ${result.missing_after}`}
                    tone={result.missing_after < result.missing_before ? "good" : "default"}
                  />
                  <StatBadge label="Outliers removed" value={result.outliers_removed} />
                </div>
                <div className="space-y-1.5">
                  {result.steps.map((s, i) => (
                    <p key={i} className="text-xs text-ink-300 font-mono">
                      → {s.detail}
                    </p>
                  ))}
                </div>
              </Card>

              {history.length > 0 && (
                <Card title="Version history" subtitle="Lineage for this dataset — undo by picking an earlier version above">
                  <div className="flex items-center gap-2 flex-wrap">
                    {history.map((h, i) => (
                      <div key={h.dataset_id} className="flex items-center gap-2">
                        <div className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-base-700 bg-base-800">
                          <History size={12} className="text-ink-500" />
                          <span className="text-xs text-ink-100">v{h.version}</span>
                          <span className="text-[11px] text-ink-500">{h.derived_by ?? "upload"}</span>
                        </div>
                        {i < history.length - 1 && <ArrowRight size={12} className="text-ink-500" />}
                      </div>
                    ))}
                  </div>
                </Card>
              )}

              <div className="flex justify-end">
                <Button disabled title="Ships in build step 3">
                  Continue to EDA →
                </Button>
              </div>
            </>
          )}
        </>
      )}
    </div>
  );
}
