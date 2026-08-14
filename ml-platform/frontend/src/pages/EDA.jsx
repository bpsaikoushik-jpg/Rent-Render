import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ScatterChart,
  Scatter,
  Cell,
} from "recharts";
import { Lightbulb, TrendingUp, AlertTriangle, BarChart3 } from "lucide-react";
import Card from "../components/ui/Card.jsx";
import Button from "../components/ui/Button.jsx";
import { datasetsApi, edaApi } from "../api/client.js";

const OBS_ICON = {
  correlation: TrendingUp,
  skew: BarChart3,
  imbalance: AlertTriangle,
  missing: AlertTriangle,
  quality: Lightbulb,
};

function corrColor(v) {
  // -1 -> red, 0 -> neutral graphite, +1 -> signal amber
  const abs = Math.abs(v);
  if (v >= 0) {
    return `rgba(242, 169, 59, ${0.15 + abs * 0.65})`;
  }
  return `rgba(229, 90, 90, ${0.15 + abs * 0.65})`;
}

function CorrelationHeatmap({ correlation }) {
  if (!correlation) return null;
  const { columns, matrix } = correlation;
  return (
    <div className="overflow-x-auto">
      <table className="border-collapse">
        <thead>
          <tr>
            <th className="p-1"></th>
            {columns.map((c) => (
              <th key={c} className="text-[10px] text-ink-500 font-mono px-1 whitespace-nowrap -rotate-0">
                {c.length > 8 ? c.slice(0, 8) + "…" : c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {columns.map((rowCol, i) => (
            <tr key={rowCol}>
              <td className="text-[10px] text-ink-500 font-mono pr-2 whitespace-nowrap text-right">{rowCol}</td>
              {matrix[i].map((v, j) => (
                <td key={j} className="p-0">
                  <div
                    title={`${rowCol} vs ${columns[j]}: ${v.toFixed(2)}`}
                    className="w-9 h-9 flex items-center justify-center text-[10px] font-mono text-ink-100 border border-base-950"
                    style={{ backgroundColor: corrColor(v) }}
                  >
                    {v.toFixed(1)}
                  </div>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function BoxPlotRow({ box }) {
  const { min, q1, median, q3, max } = box;
  const range = max - min || 1;
  const pct = (v) => ((v - min) / range) * 100;
  return (
    <div className="flex items-center gap-3 py-2 border-b border-base-800 last:border-0">
      <span className="text-xs text-ink-300 w-32 shrink-0 truncate">{box.column}</span>
      <div className="flex-1 relative h-5">
        <div className="absolute top-1/2 -translate-y-1/2 h-px bg-base-600 w-full" />
        <div
          className="absolute top-1/2 -translate-y-1/2 h-3 bg-signal-soft border border-signal/50 rounded-sm"
          style={{ left: `${pct(q1)}%`, width: `${pct(q3) - pct(q1)}%` }}
        />
        <div
          className="absolute top-1/2 -translate-y-1/2 w-0.5 h-4 bg-signal"
          style={{ left: `${pct(median)}%` }}
        />
      </div>
      <span className="text-[11px] text-ink-500 font-mono w-40 shrink-0 text-right">
        {box.outlier_count} outliers · med {median.toFixed(1)}
      </span>
    </div>
  );
}

export default function EDA() {
  const [datasets, setDatasets] = useState([]);
  const [datasetId, setDatasetId] = useState("");
  const [running, setRunning] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  useEffect(() => {
    datasetsApi.list().then(setDatasets).catch((err) => setError(err.message));
  }, []);

  const run = async () => {
    setRunning(true);
    setError(null);
    setResult(null);
    try {
      const res = await edaApi.run(datasetId);
      setResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6 max-w-6xl">
      <Card title="1. Choose a dataset">
        <div className="flex gap-3">
          <select
            value={datasetId}
            onChange={(e) => setDatasetId(e.target.value)}
            className="flex-1 bg-base-800 border border-base-700 rounded-lg px-3 py-2 text-sm text-ink-100 outline-none focus:border-signal/50"
          >
            <option value="">Select a dataset...</option>
            {datasets.map((d) => (
              <option key={d.dataset_id} value={d.dataset_id}>
                {d.filename} {d.version > 1 ? `(v${d.version})` : ""} — {d.rows.toLocaleString()} rows
              </option>
            ))}
          </select>
          <Button onClick={run} disabled={!datasetId || running}>
            {running ? "Analyzing..." : "Run EDA"}
          </Button>
        </div>
      </Card>

      {error && (
        <div className="text-sm text-bad bg-bad/10 border border-bad/30 rounded-lg px-3 py-2">{error}</div>
      )}

      {result && (
        <>
          <Card title="Automatic observations" subtitle={`${result.observations.length} findings`}>
            <div className="space-y-2">
              {result.observations.map((o, i) => {
                const Icon = OBS_ICON[o.category] ?? Lightbulb;
                return (
                  <div
                    key={i}
                    className={`flex items-start gap-2.5 text-sm px-3 py-2 rounded-lg border ${
                      o.severity === "warning"
                        ? "border-bad/30 bg-bad/5 text-ink-100"
                        : "border-base-700 bg-base-800/50 text-ink-100"
                    }`}
                  >
                    <Icon size={15} className={o.severity === "warning" ? "text-bad mt-0.5" : "text-signal mt-0.5"} />
                    {o.text}
                  </div>
                );
              })}
            </div>
          </Card>

          {result.correlation && (
            <Card title="Correlation matrix" subtitle="Amber = positive, red = negative, intensity = strength">
              <CorrelationHeatmap correlation={result.correlation} />
            </Card>
          )}

          {result.box_plots.length > 0 && (
            <Card title="Box plots" subtitle="Min / Q1–Q3 (box) / median (line) / max, with IQR outlier count">
              <div>
                {result.box_plots.map((b) => (
                  <BoxPlotRow key={b.column} box={b} />
                ))}
              </div>
            </Card>
          )}

          {result.histograms.length > 0 && (
            <Card
              title="Distributions"
              subtitle={result.truncated_numeric ? "Showing first 15 numeric columns" : undefined}
            >
              <div className="grid grid-cols-2 gap-4">
                {result.histograms.map((h) => {
                  const chartData = h.counts.map((count, i) => ({
                    bin: ((h.bin_edges[i] + h.bin_edges[i + 1]) / 2).toFixed(1),
                    count,
                  }));
                  return (
                    <div key={h.column}>
                      <p className="text-xs text-ink-300 mb-1">
                        {h.column}{" "}
                        <span className="text-ink-500 font-mono">
                          (skew {h.skewness > 0 ? "+" : ""}
                          {h.skewness})
                        </span>
                      </p>
                      <ResponsiveContainer width="100%" height={140}>
                        <BarChart data={chartData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#212936" vertical={false} />
                          <XAxis dataKey="bin" tick={{ fontSize: 9, fill: "#7C8798" }} interval={3} />
                          <YAxis tick={{ fontSize: 9, fill: "#7C8798" }} width={30} />
                          <Tooltip
                            contentStyle={{ background: "#161C26", border: "1px solid #212936", fontSize: 12 }}
                          />
                          <Bar dataKey="count" fill="#F2A93B" radius={[2, 2, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  );
                })}
              </div>
            </Card>
          )}

          {result.count_plots.length > 0 && (
            <Card
              title="Categorical breakdown"
              subtitle={result.truncated_categorical ? "Showing first 10 categorical columns" : undefined}
            >
              <div className="grid grid-cols-2 gap-4">
                {result.count_plots.map((c) => {
                  const chartData = c.categories.map((cat, i) => ({ category: cat, count: c.counts[i] }));
                  if (c.other_count > 0) chartData.push({ category: "Other", count: c.other_count });
                  return (
                    <div key={c.column}>
                      <p className="text-xs text-ink-300 mb-1">{c.column}</p>
                      <ResponsiveContainer width="100%" height={140}>
                        <BarChart data={chartData} layout="vertical" margin={{ left: 10 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#212936" horizontal={false} />
                          <XAxis type="number" tick={{ fontSize: 9, fill: "#7C8798" }} />
                          <YAxis
                            type="category"
                            dataKey="category"
                            tick={{ fontSize: 9, fill: "#7C8798" }}
                            width={70}
                          />
                          <Tooltip
                            contentStyle={{ background: "#161C26", border: "1px solid #212936", fontSize: 12 }}
                          />
                          <Bar dataKey="count" fill="#4CC38A" radius={[0, 2, 2, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  );
                })}
              </div>
            </Card>
          )}

          {result.scatter_pairs.length > 0 && (
            <Card title="Strongest relationships" subtitle="Top correlated numeric pairs, sampled">
              <div className="grid grid-cols-2 gap-4">
                {result.scatter_pairs.map((s) => (
                  <div key={`${s.x_column}-${s.y_column}`}>
                    <p className="text-xs text-ink-300 mb-1">
                      {s.x_column} vs {s.y_column}{" "}
                      <span className="text-ink-500 font-mono">(r={s.correlation})</span>
                    </p>
                    <ResponsiveContainer width="100%" height={160}>
                      <ScatterChart margin={{ top: 5, right: 10, bottom: 5, left: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#212936" />
                        <XAxis type="number" dataKey={0} name={s.x_column} tick={{ fontSize: 9, fill: "#7C8798" }} />
                        <YAxis type="number" dataKey={1} name={s.y_column} tick={{ fontSize: 9, fill: "#7C8798" }} />
                        <Tooltip
                          cursor={{ strokeDasharray: "3 3" }}
                          contentStyle={{ background: "#161C26", border: "1px solid #212936", fontSize: 12 }}
                        />
                        <Scatter data={s.points} fill="#F2A93B" fillOpacity={0.6}>
                          {s.points.map((_, i) => (
                            <Cell key={i} />
                          ))}
                        </Scatter>
                      </ScatterChart>
                    </ResponsiveContainer>
                  </div>
                ))}
              </div>
            </Card>
          )}

          <Card title="Missing value heatmap" subtitle="Share of missing values per column">
            <div className="space-y-1.5">
              {result.missing_heatmap.columns.map((col, i) => {
                const pct = result.missing_heatmap.missing_pct[i];
                if (pct === 0) return null;
                return (
                  <div key={col} className="flex items-center gap-2">
                    <span className="text-xs text-ink-300 w-32 shrink-0 truncate">{col}</span>
                    <div className="flex-1 h-2 bg-base-800 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-bad"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <span className="text-[11px] text-ink-500 font-mono w-12 text-right">{pct}%</span>
                  </div>
                );
              })}
              {result.missing_heatmap.missing_pct.every((p) => p === 0) && (
                <p className="text-xs text-ink-500">No missing values in any column.</p>
              )}
            </div>
          </Card>

          <div className="flex justify-end">
            <Button disabled title="Ships in build step 4">
              Continue to Feature Engineering →
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
