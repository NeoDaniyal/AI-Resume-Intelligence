import { useState } from "react";
import { generateResume } from "../api/builderApi";

import ResultViewer from "../components/common/ResultViewer";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

const initialData = {
  personal_info: {
    full_name: "",
    email: "",
    phone: "",
    location: "",
    linkedin: "",
    github: "",
    portfolio: "",
  },
  target_role: "Data Scientist",
  education: [],
  experience: [],
  projects: [],
  skills: [],
  certifications: [],
  achievements: [],
  job_description: null,
};

const ResumeBuilder = () => {
  const [jsonInput, setJsonInput] = useState(
    JSON.stringify(initialData, null, 2)
  );
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleGenerate = async () => {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const parseData = JSON.parse(jsonInput);
      const response = await generateResume(parseData);
      setResult(response);
    } catch (error) {
      setError(
        error.response?.data?.detail ||
          error.message ||
          "Resume generation failed."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">GENERATIVE AI</p>
          <h1>AI Resume Builder</h1>
          <p className="page-subtitle">
            Generate a professional resume using your background and career goals.
          </p>
        </div>
      </header>

      <section className="content-card">
        <h2>Resume Information</h2>
        <p className="helper-text">
          Enter your information in JSON format. Only include details that are
          factually accurate.
        </p>
        <div className="form-group">
          <textarea
            className="code-input"
            rows={24}
            value={jsonInput}
            onChange={(event) => setJsonInput(event.target.value)}
          />
        </div>
        <button
          className="primary-button"
          onClick={handleGenerate}
          disabled={loading}
        >
          Generate Resume
        </button>
      </section>

      <ErrorMessage message={error} />
      {loading && <LoadingSpinner text="Generating Resume Using Local AI..." />}
      <ResultViewer title="Generated Resume" data={result} />
    </div>
  );
};

export default ResumeBuilder;