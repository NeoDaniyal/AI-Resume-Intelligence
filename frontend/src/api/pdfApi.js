import api from "./api";

export const exportResumePDF = async (resumeData) => {
  const response = await api.post("/resume-pdf/export", resumeData, {
    responseType: "blob",
  });
  return response.data;
};

export const analyzeCustomTemplate = async (imageFile) => {
  const formData = new FormData();
  formData.append("file", imageFile);
  const response = await api.post("/resume-pdf/analyze-template", formData);
  return response.data;
};

export const exportCustomResumePDF = async (resumeDataWithLayout) => {
  const response = await api.post("/resume-pdf/export-custom", resumeDataWithLayout, {
    responseType: "blob",
  });
  return response.data;
};