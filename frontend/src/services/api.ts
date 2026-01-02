import axios from "axios";

const api = axios.create({
  baseURL: "/api",
});

export default api;

export async function startTraining(payload: any) {
  const res = await api.post("/train/start", payload);
  return res.data;
}

export async function stopTraining(jobId: string) {
  const res = await api.post(`/train/stop/${jobId}`);
  return res.data;
}

export async function getTrainingStatus(jobId: string) {
  const res = await api.get(`/train/status/${jobId}`);
  return res.data;
}

export async function fetchSystemMetrics() {
  const res = await api.get("/system/metrics");
  return res.data;
}

export async function chatCompletions(payload: any) {
  const res = await api.post("/chat/completions", payload);
  return res.data;
}

// Evaluation
export async function startEvaluation(payload: any) {
  const res = await api.post("/eval/start", payload);
  return res.data;
}

export async function getEvaluationStatus(jobId: string) {
  const res = await api.get(`/eval/status/${jobId}`);
  return res.data;
}

export async function getEvaluationResult(jobId: string) {
  const res = await api.get(`/eval/result/${jobId}`);
  return res.data;
}

export async function getEvaluationHistory() {
  const res = await api.get("/eval/history");
  return res.data;
}

