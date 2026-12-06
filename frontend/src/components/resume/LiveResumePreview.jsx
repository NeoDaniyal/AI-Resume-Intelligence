function LiveResumePreview({ data, template = "modern" }) {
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

  return (
    <div className={`resume-paper template-${template}`}>
      <header className="paper-header">
        <h1>{info.full_name || "Your Full Name"}</h1>
        <p className="paper-role">{data?.target_role || "Target Role"}</p>
        <div className="paper-contact">
          {contactParts.length > 0
            ? contactParts.join("  •  ")
            : "email@example.com  •  +91 98765 43210  •  Location"}
        </div>
      </header>

      {data?.professional_summary && (
        <section className="paper-section">
          <h3>PROFESSIONAL SUMMARY</h3>
          <p>{data.professional_summary}</p>
        </section>
      )}

      {skills.length > 0 && (
        <section className="paper-section">
          <h3>TECHNICAL & CORE SKILLS</h3>
          <div className="paper-skills">
            {skills.map((skill, idx) => (
              <span key={idx} className="paper-skill-tag">
                {typeof skill === "string" ? skill : skill.name}
              </span>
            ))}
          </div>
        </section>
      )}

      {experience.length > 0 && (
        <section className="paper-section">
          <h3>WORK EXPERIENCE</h3>
          {experience.map((exp, idx) => (
            <div key={idx} className="paper-item">
              <div className="paper-item-top">
                <strong>{exp.title || exp.role || "Role Title"}</strong>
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
      )}

      {projects.length > 0 && (
        <section className="paper-section">
          <h3>KEY PROJECTS</h3>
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
      )}

      {education.length > 0 && (
        <section className="paper-section">
          <h3>EDUCATION</h3>
          {education.map((edu, idx) => (
            <div key={idx} className="paper-item">
              <div className="paper-item-top">
                <strong>{edu.degree || "Degree"}</strong>
                <span>{edu.year}</span>
              </div>
              <div className="paper-item-sub">{edu.institution}</div>
            </div>
          ))}
        </section>
      )}

      {certifications.length > 0 && (
        <section className="paper-section">
          <h3>CERTIFICATIONS</h3>
          <p>{certifications.join("  •  ")}</p>
        </section>
      )}
    </div>
  );
}

export default LiveResumePreview;