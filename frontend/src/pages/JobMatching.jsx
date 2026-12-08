import { useState } from "react";
import {
  Target,
  CheckCircle2,
  AlertTriangle,
  PlusCircle,
  Sparkles,
  Lightbulb,
} from "lucide-react";
import { matchResumeToJobs, analyzeJobDescription } from "../api/matchingApi";
import { useResumeWorkspace } from "../context/ResumeContext";
import ActiveResumeSelector from "../components/resume/ActiveResumeSelector";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

function normalizeArray(val) {
  if (!val) return [];
  if (Array.isArray(val)) {
    return val
      .map((item) =>
        typeof item === "string"
          ? item
          : item?.skill || item?.name || item?.keyword || JSON.stringify(item)
      )
      .filter(Boolean);
  }
  return [];
}

function normalizeScore(raw) {
  if (raw === undefined || raw === null || Number.isNaN(Number(raw))) return null;
  const num = Number(raw);
  return Math.round(num <= 1 ? num * 100 : num);
}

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
  const [showRawGap, setShowRawGap] = useState(false);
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

  // Unwrap nested payload if backend wraps result inside .analysis / .gap_analysis / .result
  const report =
    gapResult?.gap_analysis || gapResult?.analysis || gapResult?.result || gapResult || null;

  const matchedSkills = normalizeArray(
    report?.matched_skills ||
      report?.matching_skills ||
      report?.skills_matched ||
      report?.present_skills ||
      report?.common_skills
  );

  const missingSkills = normalizeArray(
    report?.missing_skills ||
      report?.skill_gaps ||
      report?.skills_missing ||
      report?.unmatched_skills ||
      report?.gaps
  );

  const extraSkills = normalizeArray(
    report?.extra_skills || report?.additional_skills || report?.bonus_skills
  );

  const recommendations = normalizeArray(
    report?.recommendations ||
      report?.suggestions ||
      report?.improvement_tips ||
      report?.action_items
  );

  const matchScore = normalizeScore(
    report?.match_score ??
      report?.overall_score ??
      report?.ats_score ??
      report?.similarity_score ??
      report?.score
  );

  const semanticScore = normalizeScore(
    report?.semantic_similarity ?? report?.semantic_score
  );

  const keywordScore = normalizeScore(
    report?.keyword_score ?? report?.skill_match_score ?? report?.keyword_match_percentage
  );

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
                Math.round(
                  (item.similarity_score ?? item.match_score ?? item.similarity ?? 0) * 100
                );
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

      {report && (
        <section className="content-card">
          <div className="report-header">
            <div>
              <span className="eyebrow">ATS DIAGNOSTIC REPORT</span>
              <h2>Job Alignment Breakdown</h2>
              {report?.fit_level && (
                <p className="page-subtitle">
                  Overall Fit: <strong>{report.fit_level}</strong>
                </p>
              )}
            </div>
            {matchScore !== null && (
              <div className="score-hero">
                <strong>{matchScore}%</strong>
                <span>Overall Match</span>
              </div>
            )}
          </div>

          {/* Sub-scores breakdown */}
          {(semanticScore !== null || keywordScore !== null) && (
            <div className="form-grid-2" style={{ marginBottom: 20 }}>
              {semanticScore !== null && (
                <div className="match-role-card">
                  <div className="variant-top">
                    <strong>Semantic Alignment</strong>
                    <span className="score-pill">{semanticScore}%</span>
                  </div>
                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{ width: `${Math.min(semanticScore, 100)}%` }}
                    />
                  </div>
                </div>
              )}
              {keywordScore !== null && (
                <div className="match-role-card">
                  <div className="variant-top">
                    <strong>Keyword Coverage</strong>
                    <span className="score-pill">{keywordScore}%</span>
                  </div>
                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{ width: `${Math.min(keywordScore, 100)}%` }}
                    />
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Matched Keywords */}
          <div style={{ marginBottom: 20 }}>
            <h4>Matched Keywords ({matchedSkills.length})</h4>
            {matchedSkills.length > 0 ? (
              <div className="pill-wrap">
                {matchedSkills.map((s, i) => (
                  <span key={i} className="skill-badge matched">
                    <CheckCircle2 size={13} /> {s}
                  </span>
                ))}
              </div>
            ) : (
              <p className="helper-text">No direct keyword overlaps detected.</p>
            )}
          </div>

          {/* Missing Keywords */}
          <div style={{ marginBottom: 20 }}>
            <div className="variant-top">
              <h4>Missing Keywords ({missingSkills.length})</h4>
              {missingSkills.length > 0 && (
                <button
                  type="button"
                  className="secondary-button compact-btn"
                  onClick={() => addMissingSkillsToDraft(missingSkills)}
                >
                  <PlusCircle size={14} /> Add All to Resume Builder
                </button>
              )}
            </div>
            {missingSkills.length > 0 ? (
              <div className="pill-wrap">
                {missingSkills.map((s, i) => (
                  <span key={i} className="skill-badge missing">
                    <AlertTriangle size={13} /> {s}
                  </span>
                ))}
              </div>
            ) : (
              <p className="helper-text">No missing target keywords found.</p>
            )}
          </div>

          {/* Extra / Differentiator Skills */}
          {extraSkills.length > 0 && (
            <div style={{ marginBottom: 20 }}>
              <h4>Additional Candidate Skills ({extraSkills.length})</h4>
              <div className="pill-wrap">
                {extraSkills.map((s, i) => (
                  <span key={i} className="skill-badge">
                    <Sparkles size={13} /> {s}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Recommendations / Action Items */}
          {recommendations.length > 0 && (
            <div style={{ marginBottom: 16 }}>
              <h4>Actionable Recommendations</h4>
              <ul style={{ paddingLeft: 18, margin: "8px 0", lineHeight: 1.7, fontSize: 13 }}>
                {recommendations.map((rec, i) => (
                  <li key={i}>
                    <Lightbulb size={13} style={{ display: "inline", marginRight: 6 }} />
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Optional Raw JSON Toggle for debugging custom backend keys */}
          <div style={{ marginTop: 12 }}>
            <button
              type="button"
              className="secondary-button compact-btn"
              onClick={() => setShowRawGap((prev) => !prev)}
            >
              {showRawGap ? "Hide Raw Diagnostic JSON" : "Inspect Raw Diagnostic JSON"}
            </button>
            {showRawGap && (
              <pre className="json-output" style={{ marginTop: 12 }}>
                {JSON.stringify(gapResult, null, 2)}
              </pre>
            )}
          </div>
        </section>
      )}
    </div>
  );
}

export default JobMatching;