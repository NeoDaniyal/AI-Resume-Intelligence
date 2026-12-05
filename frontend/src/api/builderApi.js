import api from "./api";

export const generateResume = async (resumeData) => {
  const response = await api.post("/resume-builder/generate", resumeData);
  return response.data;
};