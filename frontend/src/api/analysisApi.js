import api from "./api";

export const analyzeResume = async (resumeId) => {
  const response = await api.post(`/resumes/${resumeId.trim()}/analyze`);
  return response.data;
};

export const getStructuredAnalysis = async (resumeId) => {
  const response = await api.post(`/resumes/${resumeId.trim()}/structured-analysis`);
  return response.data;
};