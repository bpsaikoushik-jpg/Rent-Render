import { Routes, Route } from "react-router-dom";
import Layout from "./components/layout/Layout.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import DatasetUpload from "./pages/DatasetUpload.jsx";
import Cleaning from "./pages/Cleaning.jsx";
import EDA from "./pages/EDA.jsx";
import FeatureEngineering from "./pages/FeatureEngineering.jsx";
import Training from "./pages/Training.jsx";
import ModelComparison from "./pages/ModelComparison.jsx";
import Explainability from "./pages/Explainability.jsx";
import Prediction from "./pages/Prediction.jsx";
import Reports from "./pages/Reports.jsx";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/upload" element={<DatasetUpload />} />
        <Route path="/cleaning" element={<Cleaning />} />
        <Route path="/eda" element={<EDA />} />
        <Route path="/features" element={<FeatureEngineering />} />
        <Route path="/training" element={<Training />} />
        <Route path="/models" element={<ModelComparison />} />
        <Route path="/explainability" element={<Explainability />} />
        <Route path="/prediction" element={<Prediction />} />
        <Route path="/reports" element={<Reports />} />
      </Route>
    </Routes>
  );
}
