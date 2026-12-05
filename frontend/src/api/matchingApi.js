import api from "./api";

export const matchResumeToJobs = async (resumeId) => {
  const response = await api.post(`/job-matching/${resumeId}`);
  return response.data;
};

export const analyzeJobDescription = async (resumeId, jobDescription) => {
  const response = await api.post(`/gap-analysis/${resumeId}`, {
    job_description: jobDescription,
  });
  return response.data;
};