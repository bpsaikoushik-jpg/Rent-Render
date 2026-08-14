/** Typed-ish API client. Every function returns parsed JSON or throws
 * an Error with the backend's `detail` message so pages can show it
 * directly instead of a generic "network error". */
import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

const http = axios.create({ baseURL: API_BASE_URL, timeout: 60000 });

function unwrap(promise) {
  return promise
    .then((res) => res.data)
    .catch((err) => {
      const detail = err?.response?.data?.detail || err.message || "Request failed";
      throw new Error(detail);
    });
}

export const datasetsApi = {
  upload(file, onProgress) {
    const form = new FormData();
    form.append("file", file);
    return unwrap(
      http.post("/datasets/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (evt) => {
          if (onProgress && evt.total) onProgress(Math.round((evt.loaded / evt.total) * 100));
        },
      })
    );
  },
  list() {
    return unwrap(http.get("/datasets"));
  },
  get(datasetId) {
    return unwrap(http.get(`/datasets/${datasetId}`));
  },
};

// Modules 2-9: contracts are live (the backend returns 501 until built),
// so pages can call these today and show "not built yet" from the real
// error message rather than a hardcoded frontend string.
export const cleaningApi = {
  run(datasetId, config) {
    return unwrap(http.post(`/cleaning/${datasetId}/run`, config));
  },
  history(datasetId) {
    return unwrap(http.get(`/cleaning/${datasetId}/history`));
  },
};

export const edaApi = {
  run(datasetId) {
    return unwrap(http.post(`/eda/${datasetId}/run`));
  },
};

export const featuresApi = {
  run(datasetId, config) {
    return unwrap(http.post(`/features/${datasetId}/run`, config));
  },
};

export const trainingApi = {
  run(datasetId, config) {
    return unwrap(http.post(`/training/${datasetId}/run`, config));
  },
};

export const modelsApi = {
  leaderboard(datasetId) {
    return unwrap(http.get(`/models/${datasetId}`));
  },
};

export const predictionsApi = {
  predict(datasetId, payload) {
    return unwrap(http.post(`/predictions/${datasetId}/run`, payload));
  },
};

export const reportsApi = {
  generate(datasetId) {
    return unwrap(http.post(`/reports/${datasetId}/run`));
  },
};

export default http;
