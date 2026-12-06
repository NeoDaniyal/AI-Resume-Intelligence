import { useState } from "react";
import { Download, LayoutTemplate } from "lucide-react";
import { exportResumePDF } from "../api/pdfApi";
import { useResumeWorkspace } from "../context/ResumeContext";
import LiveResumePreview from "../components/resume/LiveResumePreview";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

const templates = [
  {
    id: "classic",
    name: "Classic Executive",
    desc: "Timeless serif typography with clean section dividers.",
  },
  {
    id: "modern",
    name: "Modern Minimal",
    desc: "Contemporary sans-serif layout with crisp cobalt accents.",
  },
  {
    id: "compact",
    name: "Compact Technical",
    desc: "High-density single-page formatting for engineering & data roles.",
  },
];

function ExportResume() {
  const { resumeDraft, template, setTemplate } = useResumeWorkspace();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleExport = async () => {
    setLoading(true);
    setError("");
    try {
      const normalizedExperience = (resumeDraft.experience || [])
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
        }));

      const normalizedProjects = (resumeDraft.projects || [])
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
        }));

      const normalizedEducation = (resumeDraft.education || [])
        .filter((edu) => (edu.degree || "").trim())
        .map((edu) => ({
          degree: edu.degree.trim(),
          institution: (edu.institution || "Institution").trim(),
          start_date: edu.start_date || null,
          end_date: edu.end_date || edu.year || null,
          grade: edu.grade || null,
        }));

      const payload = {
        personal_info: {
          full_name: (resumeDraft.personal_info.full_name || "Candidate Name").trim(),
          email: resumeDraft.personal_info.email || "candidate@example.com",
          phone: resumeDraft.personal_info.phone || "+91 00000 00000",
          location: resumeDraft.personal_info.location || "India",
          linkedin: resumeDraft.personal_info.linkedin || null,
          github: resumeDraft.personal_info.github || null,
          portfolio: resumeDraft.personal_info.portfolio || null,
        },
        professional_summary: resumeDraft.professional_summary || "",
        education: normalizedEducation,
        experience: normalizedExperience,
        projects: normalizedProjects,
        skills: resumeDraft.skills || [],
        certifications: resumeDraft.certifications || [],
        achievements: resumeDraft.achievements || [],
        target_role: resumeDraft.target_role || "Professional",
        template,
      };

      const pdfBlob = await exportResumePDF(payload);
      const url = window.URL.createObjectURL(pdfBlob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${payload.personal_info.full_name
        .toLowerCase()
        .replace(/\s+/g, "_")}_${template}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      let msg = err.message || "PDF export failed.";
      if (err.response?.data instanceof Blob) {
        try {
          const text = await err.response.data.text();
          const parsed = JSON.parse(text);
          msg = Array.isArray(parsed.detail)
            ? parsed.detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join(" | ")
            : parsed.detail || msg;
        } catch {
          // keep fallback
        }
      }
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">DOCUMENT STUDIO</p>
          <h1>Export Resume</h1>
          <p className="page-subtitle">
            Switch templates, verify your live layout, and download a print-ready PDF.
          </p>
        </div>
        <button className="primary-button" onClick={handleExport} disabled={loading}>
          <Download size={17} />
          Download PDF
        </button>
      </header>

      <ErrorMessage message={error} />
      {loading && <LoadingSpinner text="Rendering PDF document..." />}

      <div className="studio-split">
        <section className="content-card">
          <h2>Select Template</h2>
          <div className="template-picker">
            {templates.map((tpl) => (
              <button
                key={tpl.id}
                type="button"
                onClick={() => setTemplate(tpl.id)}
                className={`template-option ${template === tpl.id ? "active" : ""}`}
              >
                <LayoutTemplate size={20} />
                <div>
                  <strong>{tpl.name}</strong>
                  <p>{tpl.desc}</p>
                </div>
              </button>
            ))}
          </div>
        </section>

        <div className="studio-preview">
          <div className="preview-toolbar">
            <span>PRINT PREVIEW</span>
            <span>{template.toUpperCase()}</span>
          </div>
          <LiveResumePreview data={resumeDraft} template={template} />
        </div>
      </div>
    </div>
  );
}

export default ExportResume;