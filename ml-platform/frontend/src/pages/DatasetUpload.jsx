import { useCallback, useState } from "react";
import { UploadCloud, FileWarning, CheckCircle2 } from "lucide-react";
import Card from "../components/ui/Card.jsx";
import StatBadge from "../components/ui/StatBadge.jsx";
import Button from "../components/ui/Button.jsx";
import { datasetsApi } from "../api/client.js";

export default function DatasetUpload() {
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);
  const [summary, setSummary] = useState(null);

  const handleFile = useCallback(async (file) => {
    if (!file) return;
    setUploading(true);
    setError(null);
    setSummary(null);
    setProgress(0);
    try {
      const result = await datasetsApi.upload(file, setProgress);
      setSummary(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }, []);

  return (
    <div className="space-y-6 max-w-5xl">
      <Card title="Upload dataset" subtitle="CSV, XLSX or XLS — parsed and profiled on upload">
        <label
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragOver(false);
            handleFile(e.dataTransfer.files?.[0]);
          }}
          className={`flex flex-col items-center justify-center gap-2 border-2 border-dashed rounded-xl py-12 cursor-pointer transition-colors ${
            dragOver ? "border-signal bg-signal-soft" : "border-base-600 hover:border-signal/50"
          }`}
        >
          <UploadCloud size={28} className="text-signal" />
          <p className="text-sm text-ink-100">Drag & drop a file, or click to browse</p>
          <p className="text-xs text-ink-500">.csv · .xlsx · .xls</p>
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            className="hidden"
            onChange={(e) => handleFile(e.target.files?.[0])}
          />
        </label>

        {uploading && (
          <div className="mt-4">
            <div className="h-1.5 bg-base-800 rounded-full overflow-hidden">
              <div
                className="h-full bg-signal transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="text-xs text-ink-500 mt-1.5 font-mono">
              Uploading & profiling... {progress}%
            </p>
          </div>
        )}

        {error && (
          <div className="mt-4 flex items-center gap-2 text-bad text-sm bg-bad/10 border border-bad/30 rounded-lg px-3 py-2">
            <FileWarning size={16} /> {error}
          </div>
        )}
      </Card>

      {summary && (
        <>
          <div className="flex items-center gap-2 text-good text-sm">
            <CheckCircle2 size={16} /> Profiled "{summary.filename}"
          </div>

          <div className="grid grid-cols-4 gap-3">
            <StatBadge label="Rows" value={summary.rows.toLocaleString()} />
            <StatBadge label="Columns" value={summary.columns} />
            <StatBadge label="Memory" value={`${summary.memory_usage_mb} MB`} />
            <StatBadge label="Duplicate rows" value={summary.duplicate_rows} />
            <StatBadge
              label="Missing values"
              value={`${summary.total_missing_values} (${summary.missing_pct_overall}%)`}
              tone={summary.missing_pct_overall > 10 ? "bad" : "default"}
            />
            <StatBadge
              label="Quality score"
              value={`${summary.quality_score}/100`}
              tone={summary.quality_score > 70 ? "good" : summary.quality_score > 40 ? "default" : "bad"}
            />
            <StatBadge label="Suggested target" value={summary.suggested_target ?? "—"} />
            <StatBadge label="Suggested task" value={summary.suggested_task ?? "—"} />
          </div>

          <Card
            title="Feature breakdown"
            subtitle={`${summary.numeric_features.length} numeric · ${summary.categorical_features.length} categorical · ${summary.datetime_features.length} datetime`}
          >
            <div className="grid grid-cols-3 gap-4 text-xs">
              <div>
                <p className="text-ink-500 mb-1.5 font-mono uppercase tracking-wide">Numeric</p>
                <div className="flex flex-wrap gap-1.5">
                  {summary.numeric_features.map((f) => (
                    <span key={f} className="px-2 py-1 rounded bg-base-800 border border-base-700 text-ink-100">
                      {f}
                    </span>
                  ))}
                </div>
              </div>
              <div>
                <p className="text-ink-500 mb-1.5 font-mono uppercase tracking-wide">Categorical</p>
                <div className="flex flex-wrap gap-1.5">
                  {summary.categorical_features.map((f) => (
                    <span key={f} className="px-2 py-1 rounded bg-base-800 border border-base-700 text-ink-100">
                      {f}
                    </span>
                  ))}
                </div>
              </div>
              <div>
                <p className="text-ink-500 mb-1.5 font-mono uppercase tracking-wide">Datetime</p>
                <div className="flex flex-wrap gap-1.5">
                  {summary.datetime_features.map((f) => (
                    <span key={f} className="px-2 py-1 rounded bg-base-800 border border-base-700 text-ink-100">
                      {f}
                    </span>
                  ))}
                  {summary.datetime_features.length === 0 && (
                    <span className="text-ink-500">none detected</span>
                  )}
                </div>
              </div>
            </div>
          </Card>

          <Card title="Column profile">
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="text-left text-ink-500 font-mono uppercase tracking-wide border-b border-base-700">
                    <th className="py-2 pr-4">Column</th>
                    <th className="py-2 pr-4">Type</th>
                    <th className="py-2 pr-4">Missing</th>
                    <th className="py-2 pr-4">Unique</th>
                    <th className="py-2">Examples</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.column_profiles.map((c) => (
                    <tr key={c.name} className="border-b border-base-800">
                      <td className="py-2 pr-4 text-ink-100">{c.name}</td>
                      <td className="py-2 pr-4 text-ink-300">{c.inferred_type}</td>
                      <td className="py-2 pr-4 text-ink-300">
                        {c.missing_count} ({c.missing_pct}%)
                      </td>
                      <td className="py-2 pr-4 text-ink-300">{c.unique_count}</td>
                      <td className="py-2 text-ink-500 truncate max-w-xs">
                        {c.example_values.join(", ")}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>

          <Card title="Preview" subtitle="First 10 rows">
            <div className="overflow-x-auto">
              <table className="w-full text-xs font-mono">
                <thead>
                  <tr className="text-left text-ink-500 border-b border-base-700">
                    {summary.preview[0] &&
                      Object.keys(summary.preview[0]).map((k) => (
                        <th key={k} className="py-2 pr-4 whitespace-nowrap">
                          {k}
                        </th>
                      ))}
                  </tr>
                </thead>
                <tbody>
                  {summary.preview.map((row, i) => (
                    <tr key={i} className="border-b border-base-800">
                      {Object.values(row).map((v, j) => (
                        <td key={j} className="py-2 pr-4 whitespace-nowrap text-ink-300">
                          {v === null ? "—" : String(v)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>

          <div className="flex justify-end">
            <Button disabled title="Ships in build step 2">
              Continue to Cleaning →
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
