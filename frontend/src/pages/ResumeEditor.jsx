import { useState } from "react";
import { rewriteResume } from "../api/editorApi";

import ResultViewer from "../components/common/ResultViewer";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

const ResumeEditor = () => {
  const [text, setText] = useState("");
  const [style, setStyle] = useState("professional");
  const [targetRole, setTargetRole] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleRewrite = async () => {
    if (text.trim().length < 5) {
      setError("Enter at least 5 characters.");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await rewriteResume({
        text,
        style,
        target_role: targetRole || null,
        job_description: jobDescription || null,
        number_of_variants: 2,
      });
      setResult(response);
    } catch (error) {
      setError(
        error.response?.data?.detail ||
          error.message ||
          "Resume rewriting failed."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">AI WRITING ASSISTANT</p>
          <h1>Resume Editor</h1>
          <p className="page-subtitle">
            Rewrite, improve and tailor your resume.
          </p>
        </div>
      </header>

      <section className="content-card">
        <div className="form-group">
          <label>Original Content</label>
          <textarea
            rows={7}
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="Paste your resume section or bullet point..."
          />
        </div>

        <div className="form-group">
          <label>Rewrite Style</label>
          <select
            value={style}
            onChange={(event) => setStyle(event.target.value)}
          >
            <option value="professional">Professional</option>
            <option value="concise">Concise</option>
            <option value="action_oriented">Action Oriented</option>
            <option value="ats_optimized">ATS Optimized</option>
            <option value="job_tailored">Job Tailored</option>
          </select>
        </div>

        <div className="form-group">
          <label>Target Role</label>
          <input
            value={targetRole}
            onChange={(event) => setTargetRole(event.target.value)}
            placeholder="e.g. Data Scientist"
          />
        </div>

        <div className="form-group">
          <label>Job Description (Optional)</label>
          <textarea
            rows={6}
            value={jobDescription}
            onChange={(event) => setJobDescription(event.target.value)}
            placeholder="Paste target job description..."
          />
        </div>

        <button
          className="primary-button"
          onClick={handleRewrite}
          disabled={loading}
        >
          Rewrite Resume
        </button>
      </section>

      <ErrorMessage message={error} />
      {loading && <LoadingSpinner text="Improving resume content..." />}
      <ResultViewer title="Rewrite Result" data={result} />
    </div>
  );
};

export default ResumeEditor;