import { useState } from "react";
import { Target, CheckCircle2, AlertTriangle, PlusCircle } from "lucide-react";
import { matchResumeToJobs, analyzeJobDescription } from "../api/matchingApi";
import { useResumeWorkspace } from "../context/ResumeContext";
import ActiveResumeSelector from "../components/resume/ActiveResumeSelector";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

function JobMatching() {
  const {
    activeResumeId,
    resumeDraft,
    setResumeDraft,
    jobMatchesResult: jobMatches,
    setJobMatchesResult: setJobMatches,
    gapAnalysisResult: gapResult,
    setGapAnalysisResult: setGapResult,
  } = useResumeWorkspace();

  const [jobDescription, setJobDescription] = useState("");
  const [addedNotice, setAddedNotice] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runJobMatching = async () => {
    if (!activeResumeId.trim()) {
      setError("Please select or upload a resume first.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const res = await matchResumeToJobs(activeResumeId.trim());
      setJobMatches(res);
    } catch (err) {
      setError(err.response?.data?.detail || "Job matching failed.");
    } finally {
      setLoading(false);
    }
  };

  const runGapAnalysis = async () => {
    if (!activeResumeId.trim()) {
      setError("Please select or upload a resume first.");
      return;
    }
    if (jobDescription.trim().length < 30) {
      setError("Paste at least 30 characters of the job description.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const res = await analyzeJobDescription(activeResumeId.trim(), jobDescription);
      setGapResult(res);
    } catch (err) {
      setError(err.response?.data?.detail || "Gap analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  const addMissingSkillsToDraft = (missingList) => {
    const merged = Array.from(new Set([...resumeDraft.skills, ...missingList]));
    setResumeDraft((prev) => ({ ...prev, skills: merged }));
    setAddedNotice(`Added ${missingList.length} missing skills to your AI Resume Builder draft!`);
    setTimeout(() => setAddedNotice(""), 3500);
  };

  const rolesList =
    jobMatches?.matches || jobMatches?.recommended_roles || jobMatches?.roles || [];
  const missingSkills = gapResult?.missing_skills || [];
  const matchedSkills = gapResult?.matched_skills || [];
  const matchScore =
    gapResult?.match_score ?? gapResult?.similarity_score ?? gapResult?.score;

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">ATS & SEMANTIC INTELLIGENCE</p>
          <h1>Job Matching & Skill Gap</h1>
          <p className="page-subtitle">
            Benchmark your resume against target roles and close keyword gaps in one click.
          </p>
        </div>
      </header>

      <section className="content-card">
        <ActiveResumeSelector />
        <div style={{ marginTop: 16 }}>
          <button className="primary-button" onClick={runJobMatching} disabled={loading}>
            <Target size={16} />
            Discover Best-Fit Roles
          </button>
        </div>
      </section>

      {rolesList.length > 0 && (
        <section className="content-card">
          <h2>Recommended Career Matches</h2>
          <div className="tool-grid">
            {rolesList.map((item, idx) => {
              const title = item.role || item.title || item.job_title || `Role #${idx + 1}`;
              const pct =
                item.match_percentage ??
                Math.round((item.similarity_score ?? item.match_score ?? item.similarity ?? 0) * 100);
              return (
                <div key={idx} className="match-role-card">
                  <div className="variant-top">
                    <strong>{title}</strong>
                    <span className="score-pill">{pct}% Match</span>
                  </div>
                  <div className="progress-track">
                    <div className="progress-fill" style={{ width: `${Math.min(pct, 100)}%` }} />
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      <section className="content-card">
        <h2>Target Job Description Scanner</h2>
        <div className="form-group">
          <label>Paste Job Description</label>
          <textarea
            rows={7}
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Paste the full job posting here to compute your ATS keyword score..."
          />
        </div>
        <button className="primary-button" onClick={runGapAnalysis} disabled={loading}>
          Analyze Skill Gap
        </button>
      </section>

      <ErrorMessage message={error} />
      {addedNotice && <div className="success-panel">{addedNotice}</div>}
      {loading && <LoadingSpinner text="Running semantic similarity & gap analysis..." />}

      {gapResult && (
        <section className="content-card">
          <div className="report-header">
            <div>
              <span className="eyebrow">ATS DIAGNOSTIC REPORT</span>
              <h2>Job Alignment Breakdown</h2>
            </div>
            {matchScore !== undefined && (
              <div className="score-hero">
                <strong>
                  {Math.round(matchScore <= 1 ? matchScore * 100 : matchScore)}%
                </strong>
                <span>ATS Score</span>
              </div>
            )}
          </div>

          {matchedSkills.length > 0 && (
            <div style={{ marginBottom: 20 }}>
              <h4>Matched Keywords ({matchedSkills.length})</h4>
              <div className="pill-wrap">
                {matchedSkills.map((s, i) => (
                  <span key={i} className="skill-badge matched">
                    <CheckCircle2 size={13} /> {s}
                  </span>
                ))}
              </div>
            </div>
          )}

          {missingSkills.length > 0 && (
            <div>
              <div className="variant-top">
                <h4>Missing Keywords ({missingSkills.length})</h4>
                <button
                  type="button"
                  className="secondary-button compact-btn"
                  onClick={() => addMissingSkillsToDraft(missingSkills)}
                >
                  <PlusCircle size={14} /> Add All to Resume Builder
                </button>
              </div>
              <div className="pill-wrap">
                {missingSkills.map((s, i) => (
                  <span key={i} className="skill-badge missing">
                    <AlertTriangle size={13} /> {s}
                  </span>
                ))}
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

export default JobMatching;