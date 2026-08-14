import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  UploadCloud,
  SprayCan,
  BarChart3,
  Wand2,
  Cpu,
  Trophy,
  Eye,
  Target,
  FileText,
} from "lucide-react";

const NAV_SECTIONS = [
  {
    label: "Overview",
    items: [{ to: "/", label: "Dashboard", icon: LayoutDashboard, end: true }],
  },
  {
    label: "Pipeline",
    items: [
      { to: "/upload", label: "Dataset", icon: UploadCloud },
      { to: "/cleaning", label: "Cleaning", icon: SprayCan },
      { to: "/eda", label: "EDA", icon: BarChart3 },
      { to: "/features", label: "Feature Engineering", icon: Wand2 },
      { to: "/training", label: "Training", icon: Cpu },
    ],
  },
  {
    label: "Results",
    items: [
      { to: "/models", label: "Leaderboard", icon: Trophy },
      { to: "/explainability", label: "Explainability", icon: Eye },
      { to: "/prediction", label: "Predict", icon: Target },
      { to: "/reports", label: "Reports", icon: FileText },
    ],
  },
];

export default function Sidebar() {
  return (
    <aside className="w-64 shrink-0 border-r border-base-700 bg-base-900/60 flex flex-col">
      <div className="px-5 py-6 flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-md bg-signal/15 border border-signal/40 flex items-center justify-center">
          <span className="text-signal font-mono text-sm font-medium">ML</span>
        </div>
        <div>
          <p className="font-display font-semibold text-ink-100 leading-tight">ML Platform</p>
          <p className="text-[11px] text-ink-500 font-mono">v0.1 · Module 1</p>
        </div>
      </div>

      <nav className="flex-1 px-3 space-y-6 overflow-y-auto">
        {NAV_SECTIONS.map((section) => (
          <div key={section.label}>
            <p className="px-3 mb-2 text-[11px] uppercase tracking-wider text-ink-500 font-mono">
              {section.label}
            </p>
            <div className="space-y-1">
              {section.items.map(({ to, label, icon: Icon, end }) => (
                <NavLink
                  key={to}
                  to={to}
                  end={end}
                  className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
                >
                  <Icon size={16} strokeWidth={2} />
                  {label}
                </NavLink>
              ))}
            </div>
          </div>
        ))}
      </nav>

      <div className="px-5 py-4 border-t border-base-700">
        <p className="text-[11px] text-ink-500 font-mono">Backend: localhost:8000</p>
      </div>
    </aside>
  );
}
