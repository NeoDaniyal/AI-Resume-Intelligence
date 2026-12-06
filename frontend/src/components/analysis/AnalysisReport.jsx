import { Award, Briefcase, CheckCircle2, GraduationCap } from "lucide-react";

function AnalysisReport({ analysis, structured }) {
  if (!analysis && !structured) return null;

  const skills =
    structured?.skills ||
    analysis?.extracted_skills ||
    analysis?.skills ||
    [];
  const predictedRole =
    analysis?.predicted_role ||
    analysis?.top_role ||
    structured?.target_role;
  const confidence = analysis?.confidence || analysis?.match_score;

  return (
    <div className="report-stack">
      {analysis && (
        <section className="content-card">
          <div className="report-header">
            <div>
              <span className="eyebrow">AI PROFILE INSIGHTS</span>
              <h2>Career & Skill Analysis</h2>
            </div>
            {predictedRole && (
              <div className="role-pill">
                <Briefcase size={16} />
                <span>{predictedRole}</span>
                {confidence && (
                  <strong>{Math.round(confidence * (confidence <= 1 ? 100 : 1))}%</strong>
                )}
              </div>
            )}
          </div>

          {skills.length > 0 && (
            <div className="report-block">
              <h4>Detected Skills ({skills.length})</h4>
              <div className="pill-wrap">
                {skills.map((skill, idx) => (
                  <span key={idx} className="skill-badge">
                    <CheckCircle2 size={13} />
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {structured && (
        <section className="content-card">
          <span className="eyebrow">PARSED STRUCTURE</span>
          <h2>Extracted Resume Sections</h2>

          <div className="structured-grid">
            <div className="mini-stat">
              <Briefcase size={18} />
              <div>
                <strong>{structured.experience?.length || 0}</strong>
                <span>Experience Entries</span>
              </div>
            </div>
            <div className="mini-stat">
              <GraduationCap size={18} />
              <div>
                <strong>{structured.education?.length || 0}</strong>
                <span>Education Entries</span>
              </div>
            </div>
            <div className="mini-stat">
              <Award size={18} />
              <div>
                <strong>{skills.length}</strong>
                <span>Verified Skills</span>
              </div>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}

export default AnalysisReport;