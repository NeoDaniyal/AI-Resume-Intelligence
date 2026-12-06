import { useState } from "react";
import { analyzeResume, getStructuredAnalysis } from "../api/analysisApi";
import { useResumeWorkspace } from "../context/ResumeContext";
import ResultViewer from "../components/common/ResultViewer";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

function Analysis() {
  const {
    savedResumes,
    activeResumeId: resumeId,
    setActiveResumeId: setResumeId,
    analysisResult: analysis,
    setAnalysisResult: setAnalysis,
    structuredResult: structured,
    setStructuredResult: setStructured,
  } = useResumeWorkspace();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runAnalysis = async () => {
    if (!resumeId.trim()) {
      setError("Enter a Resume ID.");
      return;
    }
    setLoading(true);
    setError("");

    try {
      const result = await analyzeResume(resumeId.trim());
      setAnalysis(result);
    } catch (err) {
      setError(err.response?.data?.detail || "Resume analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  const runStructuredAnalysis = async () => {
    if (!resumeId.trim()) {
      setError("Enter a Resume ID.");
      return;
    }
    setLoading(true);
    setError("");

    try {
      const result = await getStructuredAnalysis(resumeId.trim());
      setStructured(result);
    } catch (err) {
      setError(err.response?.data?.detail || "Structured analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">NLP & MACHINE LEARNING</p>
          <h1>Resume Analysis</h1>
          <p className="page-subtitle">
            Analyze resume content and extract structured information.
          </p>
        </div>
      </header>

      <section className="content-card">
        <h2>Analyze Resume</h2>

        {savedResumes?.length > 0 && (
          <div className="form-group">
            <label htmlFor="saved-resume-select">Select Uploaded Resume</label>
            <select
              id="saved-resume-select"
              value={resumeId}
              onChange={(event) => setResumeId(event.target.value)}
            >
              <option value="">-- Choose a recent upload --</option>
              {savedResumes.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name} ({item.id})
                </option>
              ))}
            </select>
          </div>
        )}

        <div className="form-group">
          <label htmlFor="analysis-resume-id">Resume ID</label>
          <input
            id="analysis-resume-id"
            value={resumeId}
            onChange={(event) => setResumeId(event.target.value)}
            placeholder="Enter uploaded Resume ID"
          />
        </div>

        <div className="button-row">
          <button
            className="primary-button"
            onClick={runAnalysis}
            disabled={loading}
          >
            Run NLP Analysis
          </button>

          <button
            className="secondary-button"
            onClick={runStructuredAnalysis}
            disabled={loading}
          >
            Extract Structured Data
          </button>
        </div>

        <ErrorMessage message={error} />
        {loading && <LoadingSpinner text="Analyzing resume..." />}
      </section>

      <ResultViewer title="NLP Analysis Results" data={analysis} />
      <ResultViewer title="Structured Extraction Result" data={structured} />
    </div>
  );
}

export default Analysis;