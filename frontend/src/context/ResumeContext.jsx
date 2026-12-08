import { createContext, useContext, useState, useEffect } from "react";

const ResumeContext = createContext(null);

const defaultDraft = {
  personal_info: {
    full_name: "Alex Johnson",
    email: "alex@example.com",
    phone: "+91 98765 43210",
    location: "Mumbai, India",
    linkedin: "linkedin.com/in/alexjohnson",
    github: "github.com/alexjohnson",
    portfolio: "",
  },
  target_role: "Data Scientist",
  professional_summary:
    "Results-driven Computer Science specialist experienced in machine learning, NLP pipelines, and scalable FastAPI backends.",
  experience: [
    {
      title: "Machine Learning Intern",
      company: "TechNova AI",
      location: "Remote",
      start_date: "Jan 2026",
      end_date: "Present",
      description:
        "Engineered automated resume parsing and semantic job-matching pipelines using Python, FastAPI, and scikit-learn.",
    },
  ],
  projects: [
    {
      name: "AI Resume Intelligence Platform",
      tech_stack: "Python, FastAPI, React, MongoDB, Ollama",
      description:
        "Built an end-to-end ATS analysis, skill-gap detection, and multi-template PDF resume studio.",
    },
  ],
  education: [
    {
      degree: "B.Tech in Data Science & AI",
      institution: "University of Mumbai",
      year: "2026",
    },
  ],
  skills: ["Python", "FastAPI", "React", "Machine Learning", "NLP", "MongoDB"],
  certifications: [],
  achievements: [],
};

export function ResumeProvider({ children }) {
  const [savedResumes, setSavedResumes] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("resumeai_uploads") || "[]");
    } catch {
      return [];
    }
  });

  const [activeResumeId, setActiveResumeIdState] = useState(() => {
    return localStorage.getItem("resumeai_active_id") || "";
  });

  const [analysisResult, setAnalysisResult] = useState(null);
  const [structuredResult, setStructuredResult] = useState(null);
  const [jobMatchesResult, setJobMatchesResult] = useState(null);
  const [gapAnalysisResult, setGapAnalysisResult] = useState(null);
  const [editorResult, setEditorResult] = useState(null);

  const [resumeDraft, setResumeDraft] = useState(() => {
    try {
      const stored = localStorage.getItem("resumeai_draft");
      return stored ? JSON.parse(stored) : defaultDraft;
    } catch {
      return defaultDraft;
    }
  });

  const [template, setTemplate] = useState("modern");

  const [customLayout, setCustomLayout] = useState(() => {
    try {
      const stored = localStorage.getItem("resumeai_custom_layout");
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  });

  useEffect(() => {
    localStorage.setItem("resumeai_uploads", JSON.stringify(savedResumes));
  }, [savedResumes]);

  useEffect(() => {
    localStorage.setItem("resumeai_active_id", activeResumeId);
  }, [activeResumeId]);

  useEffect(() => {
    localStorage.setItem("resumeai_draft", JSON.stringify(resumeDraft));
  }, [resumeDraft]);

  useEffect(() => {
    if (customLayout) {
      localStorage.setItem("resumeai_custom_layout", JSON.stringify(customLayout));
    } else {
      localStorage.removeItem("resumeai_custom_layout");
    }
  }, [customLayout]);

  const setActiveResumeId = (newId) => {
    if (newId !== activeResumeId) {
      setAnalysisResult(null);
      setStructuredResult(null);
      setJobMatchesResult(null);
      setGapAnalysisResult(null);
    }
    setActiveResumeIdState(newId);
  };

  const registerUpload = (uploadResponse, fileName) => {
    const id =
      uploadResponse?.resume_id ||
      uploadResponse?.id ||
      uploadResponse?._id ||
      "";
    if (!id) return;
    setActiveResumeId(id);
    setSavedResumes((prev) => {
      const filtered = prev.filter((item) => item.id !== id);
      return [
        {
          id,
          name: fileName || uploadResponse?.filename || `Resume ${id.slice(-6)}`,
          uploadedAt: new Date().toLocaleDateString(),
        },
        ...filtered,
      ];
    });
  };

  return (
    <ResumeContext.Provider
      value={{
        savedResumes,
        activeResumeId,
        setActiveResumeId,
        registerUpload,
        analysisResult,
        setAnalysisResult,
        structuredResult,
        setStructuredResult,
        jobMatchesResult,
        setJobMatchesResult,
        gapAnalysisResult,
        setGapAnalysisResult,
        editorResult,
        setEditorResult,
        resumeDraft,
        setResumeDraft,
        template,
        setTemplate,
        customLayout,
        setCustomLayout,
      }}
    >
      {children}
    </ResumeContext.Provider>
  );
}

export const useResumeWorkspace = () => useContext(ResumeContext);