import { useState } from "react";
import { Download, LayoutTemplate, ImagePlus, Sparkles } from "lucide-react";
import {
  exportResumePDF,
  analyzeCustomTemplate,
  exportCustomResumePDF,
} from "../api/pdfApi";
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

const defaultCustomLayout = {
  layout_type: "single_column",
  accent_color: "#1D4ED8",
  sidebar_bg: "#F1F5F9",
  header_style: "left_accent",
  section_style: "underline",
  skill_style: "comma_list",
  font_family: "Helvetica",
  sidebar_sections: ["skills", "education", "certifications"],
  main_sections: ["summary", "experience", "projects", "achievements"],
};

function ExportResume() {
  const {
    resumeDraft,
    template,
    setTemplate,
    customLayout,
    setCustomLayout,
  } = useResumeWorkspace();

  const [loading, setLoading] = useState(false);
  const [analyzingImage, setAnalyzingImage] = useState(false);
  const [referenceFileName, setReferenceFileName] = useState("");
  const [error, setError] = useState("");

  const handlePhotoUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setAnalyzingImage(true);
    setError("");
    setReferenceFileName(file.name);

    try {
      const res = await analyzeCustomTemplate(file);
      const extracted = res?.layout || res;
      if (extracted) {
        setCustomLayout({ ...defaultCustomLayout, ...extracted });
        setTemplate("custom");
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Could not analyze resume photo. Ensure Ollama vision model is running."
      );
    } finally {
      setAnalyzingImage(false);
    }
  };

  const updateCustomField = (field, value) => {
    setCustomLayout((prev) => ({
      ...(prev || defaultCustomLayout),
      [field]: value,
    }));
    setTemplate("custom");
  };

  const handleExport = async () => {
    if (template === "custom" && !customLayout) {
      setError("Upload a reference resume photo first to use the Custom Format.");
      return;
    }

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
          end_date: edu.end_date || edu.year || edu.graduation_year || null,
          grade: edu.grade || null,
        }));

      const basePayload = {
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
        template: template === "custom" ? "modern" : template,
      };

      const pdfBlob =
        template === "custom" && customLayout
          ? await exportCustomResumePDF({
              ...basePayload,
              custom_layout: customLayout,
            })
          : await exportResumePDF(basePayload);

      const url = window.URL.createObjectURL(pdfBlob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${basePayload.personal_info.full_name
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
            Switch templates, clone a custom format from a reference photo, and download a print-ready PDF.
          </p>
        </div>
        <button
          className="primary-button"
          onClick={handleExport}
          disabled={loading || analyzingImage}
        >
          <Download size={17} />
          Download PDF
        </button>
      </header>

      <ErrorMessage message={error} />
      {analyzingImage && <LoadingSpinner text="Extracting layout & colors from reference photo..." />}
      {loading && <LoadingSpinner text="Rendering PDF document..." />}

      <div className="studio-split">
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          {/* Built-in Templates */}
          <section className="content-card" style={{ marginBottom: 0 }}>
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

          {/* Custom Format (Upload Resume Photo) */}
          <section className="content-card" style={{ marginBottom: 0 }}>
            <div className="card-heading" style={{ marginBottom: 14 }}>
              <Sparkles size={20} style={{ color: "#2563eb" }} />
              <div>
                <h2>Custom Format (Upload Resume Photo)</h2>
                <p>
                  Upload a screenshot or photo of any resume layout to clone its structure & colors.
                </p>
              </div>
            </div>

            <label className="upload-zone" style={{ padding: "22px 16px" }}>
              <ImagePlus size={26} />
              <h3 style={{ fontSize: 15 }}>Upload Reference Resume Image</h3>
              <p>PNG, JPG, or WEBP (max 5 MB)</p>
              <input
                type="file"
                accept="image/png,image/jpeg,image/webp"
                onChange={handlePhotoUpload}
                disabled={analyzingImage}
              />
              {referenceFileName && (
                <span className="selected-file">{referenceFileName}</span>
              )}
            </label>

            {customLayout && (
              <div style={{ marginTop: 18 }}>
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    marginBottom: 12,
                  }}
                >
                  <strong style={{ fontSize: 13 }}>Extracted Layout Settings</strong>
                  <button
                    type="button"
                    className={`secondary-button compact-btn ${
                      template === "custom" ? "active" : ""
                    }`}
                    onClick={() => setTemplate("custom")}
                  >
                    {template === "custom" ? "Custom Active" : "Use Custom Format"}
                  </button>
                </div>

                <div className="form-grid-2">
                  <div className="form-group" style={{ marginBottom: 12 }}>
                    <label>Column Layout</label>
                    <select
                      value={customLayout.layout_type}
                      onChange={(e) => updateCustomField("layout_type", e.target.value)}
                    >
                      <option value="single_column">Single Column (ATS Safe)</option>
                      <option value="two_column_left">Two-Column (Left Sidebar)</option>
                      <option value="two_column_right">Two-Column (Right Sidebar)</option>
                    </select>
                  </div>

                  <div className="form-group" style={{ marginBottom: 12 }}>
                    <label>Accent Color ({customLayout.accent_color})</label>
                    <input
                      type="color"
                      value={customLayout.accent_color}
                      onChange={(e) => updateCustomField("accent_color", e.target.value)}
                      style={{ height: 44, padding: 4, cursor: "pointer" }}
                    />
                  </div>
                </div>

                <div className="form-grid-2">
                  <div className="form-group" style={{ marginBottom: 12 }}>
                    <label>Header Style</label>
                    <select
                      value={customLayout.header_style}
                      onChange={(e) => updateCustomField("header_style", e.target.value)}
                    >
                      <option value="left_accent">Left Accent Bar</option>
                      <option value="centered">Centered Classic</option>
                      <option value="banner">Full-Width Color Banner</option>
                    </select>
                  </div>

                  <div className="form-group" style={{ marginBottom: 12 }}>
                    <label>Section Style</label>
                    <select
                      value={customLayout.section_style}
                      onChange={(e) => updateCustomField("section_style", e.target.value)}
                    >
                      <option value="underline">Accent Underline</option>
                      <option value="tinted_bar">Tinted Section Bar</option>
                      <option value="uppercase_minimal">Minimal Uppercase</option>
                    </select>
                  </div>
                </div>

                <div className="form-group" style={{ marginBottom: 10 }}>
                  <label>Typography</label>
                  <select
                    value={customLayout.font_family}
                    onChange={(e) => updateCustomField("font_family", e.target.value)}
                  >
                    <option value="Helvetica">Modern Sans-Serif (Helvetica)</option>
                    <option value="Times-Roman">Classic Serif (Times)</option>
                  </select>
                </div>

                <p className="helper-text" style={{ margin: 0 }}>
                  Detected Header: <strong>{customLayout.header_style}</strong> · Sections:{" "}
                  <strong>{customLayout.section_style}</strong> · Font:{" "}
                  <strong>{customLayout.font_family}</strong>
                </p>
              </div>
            )}
          </section>
        </div>

        <div className="studio-preview">
          <div className="preview-toolbar">
            <span>PRINT PREVIEW</span>
            <span>{template.toUpperCase()}</span>
          </div>
          <LiveResumePreview
            data={resumeDraft}
            template={template}
            customLayout={customLayout}
          />
        </div>
      </div>
    </div>
  );
}

export default ExportResume;