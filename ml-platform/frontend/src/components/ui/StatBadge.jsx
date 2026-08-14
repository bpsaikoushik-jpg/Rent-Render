export default function StatBadge({ label, value, tone = "default" }) {
  const toneClass =
    tone === "good" ? "text-good" : tone === "bad" ? "text-bad" : "text-ink-100";
  return (
    <div className="panel px-4 py-3">
      <p className="text-[11px] uppercase tracking-wider text-ink-500 font-mono mb-1">{label}</p>
      <p className={`stat-value ${toneClass}`}>{value}</p>
    </div>
  );
}
