import { useLocation } from "react-router-dom";
import { Bell, Search } from "lucide-react";

const TITLES = {
  "/": "Dashboard",
  "/upload": "Dataset Upload & Profiling",
  "/cleaning": "Data Cleaning",
  "/eda": "Exploratory Data Analysis",
  "/features": "Feature Engineering",
  "/training": "Model Training",
  "/models": "Model Leaderboard",
  "/explainability": "Explainability",
  "/prediction": "Prediction",
  "/reports": "Reports",
};

export default function Topbar() {
  const location = useLocation();
  const title = TITLES[location.pathname] || "ML Platform";

  return (
    <header className="h-16 shrink-0 border-b border-base-700 bg-base-900/40 flex items-center justify-between px-6">
      <h1 className="text-lg font-semibold text-ink-100">{title}</h1>
      <div className="flex items-center gap-3">
        <div className="hidden md:flex items-center gap-2 bg-base-800 border border-base-700 rounded-lg px-3 py-1.5 text-ink-500">
          <Search size={14} />
          <input
            placeholder="Search datasets, models..."
            className="bg-transparent text-sm text-ink-100 placeholder:text-ink-500 outline-none w-48"
          />
        </div>
        <button className="w-9 h-9 rounded-lg bg-base-800 border border-base-700 flex items-center justify-center text-ink-300 hover:text-signal transition-colors">
          <Bell size={16} />
        </button>
      </div>
    </header>
  );
}
