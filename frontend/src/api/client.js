import axios from "axios";

const api = axios.create({
  baseURL: "/",
  headers: { "Content-Type": "application/json" },
});

export const healthCheck = () => api.get("/health");

export const uploadDocument = (file) => {
  const form = new FormData();
  form.append("file", file);
  return api.post("/api/documents/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const listDocuments = () => api.get("/api/documents/");

export const generateAssessment = (data) =>
  api.post("/api/assessments/generate", data);

export const getAssessment = (id) => api.get(`/api/assessments/${id}`);

export const submitAttempt = (assessmentId, answers) =>
  api.post(`/api/assessments/${assessmentId}/attempt`, { answers });

export const sendChatMessage = (data) => api.post("/api/chat/", data);

export const startLearningSession = (data) =>
  api.post("/api/learning/session", data);

export default api;
