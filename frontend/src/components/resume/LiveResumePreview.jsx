function LiveResumePreview({ data, template = "modern", customLayout = null }) {
  const info = data?.personal_info || {};
  const skills = data?.skills || [];
  const experience = data?.experience || [];
  const projects = data?.projects || [];
  const education = data?.education || [];
  const certifications = data?.certifications || [];

  const contactParts = [
    info.email,
    info.phone,
    info.location,
    info.linkedin,
    info.github,
    info.portfolio,
  ].filter(Boolean);

  const isCustom = template === "custom" && customLayout;
  const accent = isCustom ? customLayout.accent_color || "#1D4ED8" : undefined;
  const sidebarBg = isCustom ? customLayout.sidebar_bg || "#F1F5F9" : "#F1F5F9";
  const fontFamily =
    isCustom && customLayout.font_family === "Times-Roman"
      ? "'Times New Roman', Georgia, serif"
      : undefined;

  const sectionHeadingStyle = isCustom
    ? customLayout.section_style === "tinted_bar"
      ? {
          color: accent,
          backgroundColor: "#EFF6FF",
          borderLeft: `3px solid ${accent}`,
          borderBottom: "none",
          padding: "4px 8px",
        }
      : customLayout.section_style === "uppercase_minimal"
      ? { color: accent, borderBottom: "none" }
      : { color: accent, borderBottom: `1.5px solid ${accent}`, paddingBottom: 3 }
    : undefined;

  const renderSection = (key) => {
    if (key === "summary" && data?.professional_summary) {
      return (
        <section key="summary" className="paper-section">
          <h3 style={sectionHeadingStyle}>PROFESSIONAL SUMMARY</h3>
          <p>{data.professional_summary}</p>
        </section>
      );
    }
    if (key === "skills" && skills.length > 0) {
      return (
        <section key="skills" className="paper-section">
          <h3 style={sectionHeadingStyle}>TECHNICAL & CORE SKILLS</h3>
          <div className="paper-skills">
            {skills.map((skill, idx) => (
              <span key={idx} className="paper-skill-tag">
                {typeof skill === "string" ? skill : skill.name}
              </span>
            ))}
          </div>
        </section>
      );
    }
    if (key === "experience" && experience.length > 0) {
      return (
        <section key="experience" className="paper-section">
          <h3 style={sectionHeadingStyle}>WORK EXPERIENCE</h3>
          {experience.map((exp, idx) => (
            <div key={idx} className="paper-item">
              <div className="paper-item-top">
                <strong>{exp.job_title || exp.title || exp.role || "Role Title"}</strong>
                <span>
                  {[exp.start_date, exp.end_date].filter(Boolean).join(" – ") ||
                    exp.duration}
                </span>
              </div>
              <div className="paper-item-sub">
                {[exp.company, exp.location].filter(Boolean).join(" • ")}
              </div>
              {exp.description && <p>{exp.description}</p>}
            </div>
          ))}
        </section>
      );
    }
    if (key === "projects" && projects.length > 0) {
      return (
        <section key="projects" className="paper-section">
          <h3 style={sectionHeadingStyle}>KEY PROJECTS</h3>
          {projects.map((proj, idx) => (
            <div key={idx} className="paper-item">
              <div className="paper-item-top">
                <strong>{proj.name || proj.title || "Project Title"}</strong>
                {proj.tech_stack && <span>{proj.tech_stack}</span>}
              </div>
              {proj.description && <p>{proj.description}</p>}
            </div>
          ))}
        </section>
      );
    }
    if (key === "education" && education.length > 0) {
      return (
        <section key="education" className="paper-section">
          <h3 style={sectionHeadingStyle}>EDUCATION</h3>
          {education.map((edu, idx) => (
            <div key={idx} className="paper-item">
              <div className="paper-item-top">
                <strong>{edu.degree || "Degree"}</strong>
                <span>{edu.end_date || edu.year}</span>
              </div>
              <div className="paper-item-sub">{edu.institution}</div>
            </div>
          ))}
        </section>
      );
    }
    if (key === "certifications" && certifications.length > 0) {
      return (
        <section key="certifications" className="paper-section">
          <h3 style={sectionHeadingStyle}>CERTIFICATIONS</h3>
          <p>{certifications.join("  •  ")}</p>
        </section>
      );
    }
    return null;
  };

  const isBanner = isCustom && customLayout.header_style === "banner";
  const isCentered = isCustom && customLayout.header_style === "centered";
  const headerInlineStyle = isCustom
    ? isBanner
      ? {
          backgroundColor: accent,
          color: "#ffffff",
          padding: "16px 20px",
          borderRadius: 6,
          borderLeft: "none",
          textAlign: "left",
        }
      : isCentered
      ? {
          textAlign: "center",
          borderLeft: "none",
          borderBottom: `1.5px solid ${accent}`,
          paddingBottom: 12,
        }
      : {
          borderLeft: `4px solid ${accent}`,
          paddingLeft: 12,
          textAlign: "left",
        }
    : undefined;

  const isTwoCol = isCustom && customLayout.layout_type !== "single_column";
  const sidebarKeys = customLayout?.sidebar_sections || ["skills", "education", "certifications"];
  const mainKeys = customLayout?.main_sections || ["summary", "experience", "projects"];

  return (
    <div
      className={`resume-paper template-${isCustom ? "modern" : template}`}
      style={fontFamily ? { fontFamily } : undefined}
    >
      <header className="paper-header" style={headerInlineStyle}>
        <h1 style={isBanner ? { color: "#ffffff" } : undefined}>
          {info.full_name || "Your Full Name"}
        </h1>
        <p
          className="paper-role"
          style={isBanner ? { color: "#e2e8f0" } : accent ? { color: accent } : undefined}
        >
          {data?.target_role || "Target Role"}
        </p>
        <div
          className="paper-contact"
          style={isBanner ? { color: "#f8fafc" } : undefined}
        >
          {contactParts.length > 0
            ? contactParts.join("  •  ")
            : "email@example.com  •  +91 98765 43210  •  Location"}
        </div>
      </header>

      {isTwoCol ? (
        <div
          style={{
            display: "grid",
            gridTemplateColumns:
              customLayout.layout_type === "two_column_left" ? "34% 66%" : "66% 34%",
            gap: 18,
            marginTop: 14,
          }}
        >
          {customLayout.layout_type === "two_column_left" ? (
            <>
              <div style={{ backgroundColor: sidebarBg, padding: 12, borderRadius: 6 }}>
                {sidebarKeys.map(renderSection)}
              </div>
              <div>{mainKeys.map(renderSection)}</div>
            </>
          ) : (
            <>
              <div>{mainKeys.map(renderSection)}</div>
              <div style={{ backgroundColor: sidebarBg, padding: 12, borderRadius: 6 }}>
                {sidebarKeys.map(renderSection)}
              </div>
            </>
          )}
        </div>
      ) : (
        <>
          {["summary", "skills", "experience", "projects", "education", "certifications"].map(
            renderSection
          )}
        </>
      )}
    </div>
  );
}

export default LiveResumePreview;