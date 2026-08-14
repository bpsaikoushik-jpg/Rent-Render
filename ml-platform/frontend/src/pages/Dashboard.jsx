import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { UploadCloud, Database, ArrowRight } from "lucide-react";
import Card from "../components/ui/Card.jsx";
import Button from "../components/ui/Button.jsx";
import { datasetsApi } from "../api/client.js";

const ROADMAP = [
  { step: 1, label: "Dataset upload & profiling", status: "done" },
  { step: 2, label: "Data cleaning", status: "next" },
  { step: 3, label: "Automatic EDA", status: "pending" },
  { step: 4, label: "Feature engineering", status: "pending" },
  { step: 5, label: "Model training", status: "pending" },
  { step: 6, label: "Leaderboard & tuning", status: "pending" },
  { step: 7, label: "Explainability", status: "pending" },
  { step: 8, label: "Prediction", status: "pending" },
  { step: 9, label: "Export & PDF reports", status: "pending" },
];

export default function Dashboard() {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    datasetsApi
      .list()
      .then(setDatasets)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6 max-w-5xl">
      <Card
        className="bg-gradient-to-br from-base-900 to-base-800"
        title={null}
      >
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-display font-semibold text-ink-100">
              Upload a dataset to get started
            </h2>
            <p className="text-sm text-ink-500 mt-1 max-w-md">
              CSV, XLSX or XLS. We'll profile it automatically — types, missing
              values, quality score, and a suggested target & task.
            </p>
          </div>
          <Link to="/upload">
            <Button>
              <span className="flex items-center gap-2">
                <UploadCloud size={16} /> Upload dataset
              </span>
            </Button>
          </Link>
        </div>
      </Card>

      <Card title="Recently opened datasets" subtitle="Loaded from the backend on every visit">
        {loading && <p className="text-sm text-ink-500">Loading...</p>}
        {error && <p className="text-sm text-bad">{error}</p>}
        {!loading && !error && datasets.length === 0 && (
          <p className="text-sm text-ink-500">No datasets uploaded yet.</p>
        )}
        <div className="space-y-2">
          {datasets.map((d) => (
            <Link
              key={d.dataset_id}
              to="/upload"
              className="flex items-center justify-between px-3 py-2.5 rounded-lg border border-base-700 hover:border-signal/40 transition-colors"
            >
              <div className="flex items-center gap-3">
                <Database size={16} className="text-signal" />
                <div>
                  <p className="text-sm text-ink-100">{d.filename}</p>
                  <p className="text-xs text-ink-500 font-mono">
                    {d.rows.toLocaleString()} rows · {d.columns} cols
                  </p>
                </div>
              </div>
              <ArrowRight size={14} className="text-ink-500" />
            </Link>
          ))}
        </div>
      </Card>

      <Card title="Build roadmap" subtitle="This is a living platform — each module ships in order">
        <div className="grid grid-cols-3 gap-3">
          {ROADMAP.map((r) => (
            <div
              key={r.step}
              className={`rounded-lg border px-3 py-2.5 ${
                r.status === "done"
                  ? "border-good/40 bg-good/10"
                  : r.status === "next"
                  ? "border-signal/40 bg-signal/10"
                  : "border-base-700"
              }`}
            >
              <p className="text-[11px] font-mono text-ink-500">Step {r.step}</p>
              <p className="text-xs text-ink-100 mt-0.5">{r.label}</p>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
