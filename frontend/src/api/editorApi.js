import api from "./api";

export const rewriteResume = async (data) => {
  const response = await api.post("/resume-editor/rewrite", data);
  return response.data;
};