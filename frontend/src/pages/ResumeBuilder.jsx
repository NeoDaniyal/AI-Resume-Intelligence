import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Sparkles,
  Plus,
  Trash2,
  Wand2,
  Download,
  User,
  Briefcase,
  FolderGit2,
  GraduationCap,
  Wrench,
} from "lucide-react";
import { generateResume } from "../api/builderApi";
import { rewriteResume } from "../api/editorApi";
import { useResumeWorkspace } from "../context/ResumeContext";
import LiveResumePreview from "../components/resume/LiveResumePreview";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

const tabs = [
  { id: "personal", label: "Personal", icon: User },
  { id: "experience", label: "Experience", icon: Briefcase },
  { id: "projects", label: "Projects", icon: FolderGit2 },
  { id: "education", label: "Education", icon: GraduationCap },
  { id: "skills", label: "Skills", icon: Wrench },
];

function ResumeBuilder() {
  const navigate = useNavigate();
  const {
    resumeDraft,
    setResumeDraft,
    template,
    setTemplate,
    customLayout,
  } = useResumeWorkspace();

  const [activeTab, setActiveTab] = useState("personal");
  const [skillInput, setSkillInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [polishingIdx, setPolishingIdx] = useState(null);
  const [error, setError] = useState("");

  const updatePersonal = (field, value) => {
    setResumeDraft((prev) => ({
      ...prev,
      personal_info: { ...prev.personal_info, [field]: value },
    }));
  };

  const addExperience = () => {
    setResumeDraft((prev) => ({
      ...prev,
      experience: [
        ...prev.experience,
        {
          title: "",
          company: "",
          location: "",
          start_date: "",
          end_date: "",
          description: "",
        },
      ],
    }));
  };

  const updateExperience = (idx, field, value) => {
    setResumeDraft((prev) => ({
      ...prev,
      experience: prev.experience.map((item, i) =>
        i === idx ? { ...item, [field]: value } : item
      ),
    }));
  };

  const removeExperience = (idx) => {
    setResumeDraft((prev) => ({
      ...prev,
      experience: prev.experience.filter((_, i) => i !== idx),
    }));
  };

  const polishExperienceBullet = async (idx) => {
    const currentText = resumeDraft.experience[idx]?.description || "";
    if (currentText.trim().length < 5) {
      setError("Write a short description first before clicking AI Polish.");
      return;
    }
    setPolishingIdx(idx);
    setError("");
    try {
      const res = await rewriteResume({
        text: currentText,
        style: "action_oriented",
        target_role: resumeDraft.target_role || null,
        number_of_variants: 1,
      });
      const improved =
        res?.rewritten_variants?.[0] ||
        res?.variants?.[0] ||
        res?.rewritten_text;
      if (improved) {
        updateExperience(
          idx,
          "description",
          typeof improved === "string" ? improved : improved.text
        );
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message || "AI bullet polish failed.");
    } finally {
      setPolishingIdx(null);
    }
  };

  const addProject = () => {
    setResumeDraft((prev) => ({
      ...prev,
      projects: [...prev.projects, { name: "", tech_stack: "", description: "" }],
    }));
  };

  const updateProject = (idx, field, value) => {
    setResumeDraft((prev) => ({
      ...prev,
      projects: prev.projects.map((item, i) =>
        i === idx ? { ...item, [field]: value } : item
      ),
    }));
  };

  const addEducation = () => {
    setResumeDraft((prev) => ({
      ...prev,
      education: [...prev.education, { degree: "", institution: "", year: "" }],
    }));
  };

  const updateEducation = (idx, field, value) => {
    setResumeDraft((prev) => ({
      ...prev,
      education: prev.education.map((item, i) =>
        i === idx ? { ...item, [field]: value } : item
      ),
    }));
  };

  const addSkill = (e) => {
    e.preventDefault();
    if (!skillInput.trim()) return;
    if (!resumeDraft.skills.includes(skillInput.trim())) {
      setResumeDraft((prev) => ({
        ...prev,
        skills: [...prev.skills, skillInput.trim()],
      }));
    }
    setSkillInput("");
  };

  const handleFullGenerate = async () => {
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
          ...resumeDraft.personal_info,
          linkedin: resumeDraft.personal_info.linkedin || null,
          github: resumeDraft.personal_info.github || null,
          portfolio: resumeDraft.personal_info.portfolio || null,
        },
        target_role: resumeDraft.target_role || "Software Engineer",
        education: normalizedEducation,
        experience: normalizedExperience,
        projects: normalizedProjects,
        skills: resumeDraft.skills || [],
        certifications: resumeDraft.certifications || [],
        achievements: resumeDraft.achievements || [],
        job_description: null,
      };

      const res = await generateResume(payload);
      const generated = res?.resume || res;

      setResumeDraft((prev) => ({
        ...prev,
        professional_summary:
          generated?.professional_summary || prev.professional_summary,
        skills: generated?.skills?.length ? generated.skills : prev.skills,
        experience: generated?.experience?.length
          ? generated.experience.map((exp, i) => ({
              ...prev.experience[i],
              title: exp.job_title || exp.title || prev.experience[i]?.title || "",
              company: exp.company || prev.experience[i]?.company || "",
              start_date: exp.start_date || prev.experience[i]?.start_date || "",
              end_date: exp.end_date || prev.experience[i]?.end_date || "",
              description: Array.isArray(exp.responsibilities)
                ? exp.responsibilities.join("\n")
                : exp.description || prev.experience[i]?.description || "",
            }))
          : prev.experience,
        projects: generated?.projects?.length
          ? generated.projects.map((proj, i) => ({
              ...prev.projects[i],
              name: proj.name || prev.projects[i]?.name || "",
              tech_stack: Array.isArray(proj.technologies)
                ? proj.technologies.join(", ")
                : proj.tech_stack || prev.projects[i]?.tech_stack || "",
              description: proj.description || prev.projects[i]?.description || "",
            }))
          : prev.projects,
      }));
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(
        Array.isArray(detail)
          ? detail.map((d) => `${d.loc?.slice(1).join(".")}: ${d.msg}`).join(" | ")
          : detail || err.message || "Full AI generation failed."
      );
    } finally {
      setLoading(false);
    }
  };

  const availableTemplates = customLayout
    ? ["classic", "modern", "compact", "custom"]
    : ["classic", "modern", "compact"];

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">RESUME STUDIO</p>
          <h1>AI Resume Builder</h1>
          <p className="page-subtitle">
            Build section-by-section with inline AI rewriting and real-time A4 formatting.
          </p>
        </div>
        <div className="button-row">
          <button
            className="secondary-button"
            onClick={handleFullGenerate}
            disabled={loading}
          >
            <Sparkles size={16} />
            AI Generate Summary
          </button>
          <button
            className="primary-button"
            onClick={() => navigate("/export")}
          >
            <Download size={16} />
            Proceed to Export
          </button>
        </div>
      </header>

      <ErrorMessage message={error} />
      {loading && <LoadingSpinner text="Enhancing resume with local AI..." />}

      <div className="studio-split">
        {/* Left Editor Panel */}
        <div className="studio-editor">
          <div className="studio-tabs">
            {tabs.map((t) => {
              const Icon = t.icon;
              return (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setActiveTab(t.id)}
                  className={`studio-tab ${activeTab === t.id ? "active" : ""}`}
                >
                  <Icon size={15} />
                  {t.label}
                </button>
              );
            })}
          </div>

          {activeTab === "personal" && (
            <section className="content-card">
              <h2>Personal & Target Role</h2>
              <div className="form-grid-2">
                <div className="form-group">
                  <label>Full Name</label>
                  <input
                    value={resumeDraft.personal_info.full_name}
                    onChange={(e) => updatePersonal("full_name", e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label>Target Job Title</label>
                  <input
                    value={resumeDraft.target_role}
                    onChange={(e) =>
                      setResumeDraft({ ...resumeDraft, target_role: e.target.value })
                    }
                  />
                </div>
                <div className="form-group">
                  <label>Email</label>
                  <input
                    value={resumeDraft.personal_info.email}
                    onChange={(e) => updatePersonal("email", e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label>Phone</label>
                  <input
                    value={resumeDraft.personal_info.phone}
                    onChange={(e) => updatePersonal("phone", e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label>Location</label>
                  <input
                    value={resumeDraft.personal_info.location}
                    onChange={(e) => updatePersonal("location", e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label>LinkedIn URL</label>
                  <input
                    value={resumeDraft.personal_info.linkedin || ""}
                    onChange={(e) => updatePersonal("linkedin", e.target.value)}
                  />
                </div>
              </div>
              <div className="form-group">
                <label>Professional Summary</label>
                <textarea
                  rows={4}
                  value={resumeDraft.professional_summary}
                  onChange={(e) =>
                    setResumeDraft({
                      ...resumeDraft,
                      professional_summary: e.target.value,
                    })
                  }
                />
              </div>
            </section>
          )}

          {activeTab === "experience" && (
            <section className="content-card">
              <div className="report-header">
                <h2>Work Experience</h2>
                <button type="button" className="secondary-button compact-btn" onClick={addExperience}>
                  <Plus size={14} /> Add Role
                </button>
              </div>
              {resumeDraft.experience.map((exp, idx) => (
                <div key={idx} className="repeater-box">
                  <div className="form-grid-2">
                    <div className="form-group">
                      <label>Job Title</label>
                      <input
                        value={exp.title}
                        onChange={(e) => updateExperience(idx, "title", e.target.value)}
                        placeholder="Software Engineer"
                      />
                    </div>
                    <div className="form-group">
                      <label>Company</label>
                      <input
                        value={exp.company}
                        onChange={(e) => updateExperience(idx, "company", e.target.value)}
                        placeholder="Company Name"
                      />
                    </div>
                    <div className="form-group">
                      <label>Start Date</label>
                      <input
                        value={exp.start_date}
                        onChange={(e) => updateExperience(idx, "start_date", e.target.value)}
                        placeholder="Jan 2025"
                      />
                    </div>
                    <div className="form-group">
                      <label>End Date</label>
                      <input
                        value={exp.end_date}
                        onChange={(e) => updateExperience(idx, "end_date", e.target.value)}
                        placeholder="Present"
                      />
                    </div>
                  </div>
                  <div className="form-group">
                    <div className="variant-top">
                      <label>Impact & Achievements</label>
                      <button
                        type="button"
                        className="secondary-button compact-btn"
                        disabled={polishingIdx === idx}
                        onClick={() => polishExperienceBullet(idx)}
                      >
                        <Wand2 size={13} />
                        {polishingIdx === idx ? "Polishing..." : "AI Polish"}
                      </button>
                    </div>
                    <textarea
                      rows={3}
                      value={exp.description}
                      onChange={(e) => updateExperience(idx, "description", e.target.value)}
                    />
                  </div>
                  <button
                    type="button"
                    className="danger-link"
                    onClick={() => removeExperience(idx)}
                  >
                    <Trash2 size={13} /> Remove Entry
                  </button>
                </div>
              ))}
            </section>
          )}

          {activeTab === "projects" && (
            <section className="content-card">
              <div className="report-header">
                <h2>Projects</h2>
                <button type="button" className="secondary-button compact-btn" onClick={addProject}>
                  <Plus size={14} /> Add Project
                </button>
              </div>
              {resumeDraft.projects.map((proj, idx) => (
                <div key={idx} className="repeater-box">
                  <div className="form-grid-2">
                    <div className="form-group">
                      <label>Project Name</label>
                      <input
                        value={proj.name}
                        onChange={(e) => updateProject(idx, "name", e.target.value)}
                      />
                    </div>
                    <div className="form-group">
                      <label>Tech Stack</label>
                      <input
                        value={proj.tech_stack}
                        onChange={(e) => updateProject(idx, "tech_stack", e.target.value)}
                      />
                    </div>
                  </div>
                  <div className="form-group">
                    <label>Description</label>
                    <textarea
                      rows={3}
                      value={proj.description}
                      onChange={(e) => updateProject(idx, "description", e.target.value)}
                    />
                  </div>
                </div>
              ))}
            </section>
          )}

          {activeTab === "education" && (
            <section className="content-card">
              <div className="report-header">
                <h2>Education</h2>
                <button type="button" className="secondary-button compact-btn" onClick={addEducation}>
                  <Plus size={14} /> Add Education
                </button>
              </div>
              {resumeDraft.education.map((edu, idx) => (
                <div key={idx} className="repeater-box">
                  <div className="form-grid-2">
                    <div className="form-group">
                      <label>Degree</label>
                      <input
                        value={edu.degree}
                        onChange={(e) => updateEducation(idx, "degree", e.target.value)}
                      />
                    </div>
                    <div className="form-group">
                      <label>Institution</label>
                      <input
                        value={edu.institution}
                        onChange={(e) => updateEducation(idx, "institution", e.target.value)}
                      />
                    </div>
                    <div className="form-group">
                      <label>Graduation Year</label>
                      <input
                        value={edu.year}
                        onChange={(e) => updateEducation(idx, "year", e.target.value)}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </section>
          )}

          {activeTab === "skills" && (
            <section className="content-card">
              <h2>Skills</h2>
              <form onSubmit={addSkill} className="inline-add-row">
                <input
                  value={skillInput}
                  onChange={(e) => setSkillInput(e.target.value)}
                  placeholder="Type a skill and press Add..."
                />
                <button type="submit" className="secondary-button">
                  <Plus size={15} /> Add
                </button>
              </form>
              <div className="pill-wrap">
                {resumeDraft.skills.map((skill, idx) => (
                  <span key={idx} className="skill-badge removable">
                    {skill}
                    <button
                      type="button"
                      onClick={() =>
                        setResumeDraft((prev) => ({
                          ...prev,
                          skills: prev.skills.filter((_, i) => i !== idx),
                        }))
                      }
                    >
                      <Trash2 size={12} />
                    </button>
                  </span>
                ))}
              </div>
            </section>
          )}
        </div>

        {/* Right Live Preview */}
        <div className="studio-preview">
          <div className="preview-toolbar">
            <span>LIVE A4 PREVIEW</span>
            <div className="mini-tpl-switch">
              {availableTemplates.map((tpl) => (
                <button
                  key={tpl}
                  type="button"
                  onClick={() => setTemplate(tpl)}
                  className={template === tpl ? "active" : ""}
                >
                  {tpl}
                </button>
              ))}
            </div>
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

export default ResumeBuilder;