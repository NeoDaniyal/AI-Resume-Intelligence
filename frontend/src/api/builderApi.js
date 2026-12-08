// frontend/src/api/builderApi.js
import api from "./api";

export const generateResume = async (resumeData) => {
  const normalizedPayload = {
    personal_info: {
      full_name: (resumeData.personal_info?.full_name || "Candidate Name").trim(),
      email: resumeData.personal_info?.email || "candidate@example.com",
      phone: resumeData.personal_info?.phone || "+91 00000 00000",
      location: resumeData.personal_info?.location || "India",
      linkedin: resumeData.personal_info?.linkedin || null,
      github: resumeData.personal_info?.github || null,
      portfolio: resumeData.personal_info?.portfolio || null,
    },
    target_role: (resumeData.target_role || "Data Scientist").trim(),
    professional_summary: resumeData.professional_summary || "",
    experience: (resumeData.experience || [])
      .filter((exp) => (exp.job_title || exp.title || "").trim())
      .map((exp) => ({
        job_title: (exp.job_title || exp.title || "").trim(),
        company: (exp.company || "").trim(),
        start_date: exp.start_date || null,
        end_date: exp.end_date || null,
        responsibilities: Array.isArray(exp.responsibilities)
          ? exp.responsibilities
          : (exp.description || "")
              .split("\n")
              .map((line) => line.replace(/^[•\-*]\s*/, "").trim())
              .filter(Boolean),
      })),
    projects: (resumeData.projects || [])
      .filter((proj) => (proj.name || "").trim())
      .map((proj) => ({
        name: proj.name.trim(),
        technologies: Array.isArray(proj.technologies)
          ? proj.technologies
          : (proj.tech_stack || "")
              .split(",")
              .map((t) => t.trim())
              .filter(Boolean),
        description: (proj.description || "").trim(),
        achievements: proj.achievements || [],
      })),
    education: (resumeData.education || [])
      .filter((edu) => (edu.degree || "").trim())
      .map((edu) => ({
        degree: edu.degree.trim(),
        institution: (edu.institution || "Institution").trim(),
        start_date: edu.start_date || null,
        end_date: edu.end_date || edu.year || edu.graduation_year || null,
        grade: edu.grade || null,
      })),
    skills: resumeData.skills || [],
    certifications: resumeData.certifications || [],
    achievements: resumeData.achievements || [],
    job_description: resumeData.job_description || null,
  };

  const response = await api.post("/resume-builder/generate", normalizedPayload);
  return response.data;
};