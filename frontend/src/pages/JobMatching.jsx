import { useState } from "react";
import {
  matchResumeToJobs,
  analyzeJobDescription,
} from "../api/matchingApi";

import ResultViewer from "../components/common/ResultViewer";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

const JobMatching = () => {
  const [resumeId, setResumeId] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [jobMatch, setJobMatch] = useState(null);
  const [gapResult, setGapResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runJobMatching = async () => {
    if (!resumeId.trim()) {
      setError("Enter a resume ID.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const result = await matchResumeToJobs(resumeId.trim());
      setJobMatch(result);
    } catch (error) {
      setError(error.response?.data?.detail || "Job matching failed.");
    } finally {
      setLoading(false);
    }
  };

  const runGapAnalysis = async () => {
    if (!resumeId.trim()) {
      setError("Enter a resume ID.");
      return;
    }
    if (jobDescription.trim().length < 30) {
      setError("Job description must contain at least 30 characters.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const result = await analyzeJobDescription(
        resumeId.trim(),
        jobDescription
      );
      setGapResult(result);
    } catch (error) {
      setError(error?.response?.data?.detail || "Gap analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">CAREER MATCHING</p>
          <h1>Job Matching</h1>
          <p className="page-subtitle">
            Find suitable roles and evaluate your resume against job requirements.
          </p>
        </div>
      </header>

      <section className="content-card">
        <h2>Resume</h2>
        <div className="form-group">
          <label>Resume ID</label>
          <input
            value={resumeId}
            onChange={(event) => setResumeId(event.target.value)}
            placeholder="Enter resume ID"
          />
        </div>
        <button
          className="primary-button"
          onClick={runJobMatching}
          disabled={loading}
        >
          Find Matching Roles
        </button>
      </section>

      <section className="content-card">
        <h2>Job Description Analysis</h2>
        <div className="form-group">
          <label>Paste job description</label>
          <textarea
            rows={10}
            value={jobDescription}
            onChange={(event) => setJobDescription(event.target.value)}
            placeholder="Paste the job description here..."
          />
        </div>
        <button
          className="primary-button"
          onClick={runGapAnalysis}
          disabled={loading}
        >
          Analyze Skill Gap
        </button>
      </section>

      <ErrorMessage message={error} />
      {loading && <LoadingSpinner text="Analyzing job requirements..." />}
      <ResultViewer title="Matching Roles" data={jobMatch} />
      <ResultViewer title="Job Description Gap Analysis" data={gapResult} />
    </div>
  );
};

export default JobMatching;