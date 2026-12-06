import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
  timeout: 120000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const loginUser = async (email, password) => {
  const response = await api.post("/auth/login", {
    email,
    password,
  });

  return response.data;
};

export const registerUser = async (username, email, password) => {
  const response = await api.post("/auth/register", {
    username,
    email,
    password,
  });
  return response.data;
};

export const getCurrentUser = async () => (await api.get("/auth/me")).data;

export const getDocuments = async (conversationId) => {
  if (!conversationId) return [];

  const response = await api.get("/documents/", {
    params: { conversation_id: conversationId },
  });

  return (response.data.documents || []).map((document) => ({
    id: document.document_id,
    filename: document.filename,
    uploaded_at: document.uploaded_at,
  }));
};

export const getConversations = async () =>
  (await api.get("/conversations/")).data;

export const createConversation = async (title) =>
  (await api.post("/conversations/", { title })).data;

export const getMessages = async (id) =>
  (await api.get(`/conversations/${id}/messages`)).data;

export const askQuestion = async (id, content) =>
  (await api.post(`/conversations/${id}/ask`, { content })).data;

export const uploadDocument = async (file, conversationId) => {
  const form = new FormData();
  form.append("file", file);
  form.append("conversation_id", conversationId);

  return (await api.post("/documents/upload", form)).data;
};

export const deleteDocument = async (id) =>
  (await api.delete(`/documents/${id}`)).data;

export const renameConversation = async (id, title) =>
  (await api.patch(`/conversations/${id}`, { title })).data;

export const deleteConversation = async (id) =>
  (await api.delete(`/conversations/${id}`)).data;

export default api;
