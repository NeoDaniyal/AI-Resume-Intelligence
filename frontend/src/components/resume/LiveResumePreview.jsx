function LiveResumePreview({ data, template = "classic" }) {
  const info = data?.personal_info || {};
  const skills = data?.skills || [];
  const experience = data?.experience || [];
  const education = data?.education || [];
  const projects = data?.projects || [];

  return (
    <div className={`resume-paper template-${template}`}>
      <div className="paper-header">
        <h1>{info.full_name || "Your Full Name"}</h1>
        <p className="paper-role">{data?.target_role || "Target Job Title"}</p>
        <div className="paper-contact">
          {[info.email, info.phone, info.location, info.linkedin, info.github]
            .filter(Boolean)
            .join("  •  ") || "email@example.com  •  +91 98765 43210  •  City, Country"}
        </div>
      </div>

      {data?.professional_summary && (
        <div className="paper-section">
          <h3>PROFESSIONAL SUMMARY</h3>
          <p>{data.professional_summary}</p>
        </div>
      )}

      {skills.length > 0 && (
        <div className="paper-section">
          <h3>CORE SKILLS</h3>
          <div className="paper-skills">
            {skills.map((skill, idx) => (
              <span key={idx} className="paper-skill-tag">
                {typeof skill === "string" ? skill : skill.name}
              </span>
            ))}
          </div>
        </div>
      )}

      {experience.length > 0 && (
        <div className="paper-section">
          <h3>EXPERIENCE</h3>
          {experience.map((exp, idx) => (
            <div key={idx} className="paper-item">
              <div className="paper-item-top">
                <strong>{exp.role || exp.title}</strong>
                <span>{exp.duration || exp.dates}</span>
              </div>
              <div className="paper-item-sub">{exp.company}</div>
              <p>{exp.description}</p>
            </div>
          ))}
        </div>
      )}

      {projects.length > 0 && (
        <div className="paper-section">
          <h3>PROJECTS</h3>
          {projects.map((proj, idx) => (
            <div key={idx} className="paper-item">
              <strong>{proj.name || proj.title}</strong>
              <p>{proj.description}</p>
            </div>
          ))}
        </div>
      )}

      {education.length > 0 && (
        <div className="paper-section">
          <h3>EDUCATION</h3>
          {education.map((edu, idx) => (
            <div key={idx} className="paper-item">
              <div className="paper-item-top">
                <strong>{edu.degree}</strong>
                <span>{edu.year}</span>
              </div>
              <div className="paper-item-sub">{edu.institution}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default LiveResumePreview;