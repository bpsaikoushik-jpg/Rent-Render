import { Construction } from "lucide-react";
import Card from "../components/ui/Card.jsx";

export default function Training() {
  return (
    <div className="max-w-3xl">
      <Card title="Model Training" subtitle="Task auto-detection + classification/regression/clustering models">
        <div className="flex flex-col items-center text-center gap-3 py-10">
          <div className="w-12 h-12 rounded-full bg-signal-soft border border-signal/30 flex items-center justify-center">
            <Construction size={20} className="text-signal" />
          </div>
          <p className="text-sm text-ink-100">This module isn't built yet</p>
          <p className="text-xs text-ink-500 max-w-sm">
            The page, route and backend endpoint all exist and are wired together —
            this is build step 5 in the roadmap (see README.md). Nothing here
            is a placeholder pretending to be finished; it's a real 501 from the API.
          </p>
        </div>
      </Card>
    </div>
  );
}
