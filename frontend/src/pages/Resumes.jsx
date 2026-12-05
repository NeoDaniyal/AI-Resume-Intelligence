import { useState } from "react";
import ResumeUpload from "../components/resume/ResumeUpload";
import { FileText, CheckCircle2 } from "lucide-react";

function Resumes() {
  const [uploadedResume, setUploadedResume] = useState(null);

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">RESUME MANAGEMENT</p>
          <h1>My Resumes</h1>
          <p className="page-subtitle">
            Upload your resume to begin analysis.
          </p>
        </div>
      </header>

      <section className="content-card">
        <div className="card-heading">
          <FileText size={22} />
          <div>
            <h2>Upload Resume</h2>
            <p>Upload an existing resume to analyze and improve it.</p>
          </div>
        </div>

        <ResumeUpload onUploadSuccess={setUploadedResume} />

        {uploadedResume && (
          <div className="success-panel">
            <CheckCircle2 size={20} />
            <div>
              <h3>Resume uploaded successfully</h3>
              <p>Your resume has been received by the backend.</p>
            </div>
          </div>
        )}
      </section>

      {uploadedResume && (
        <section className="content-card">
          <h2>Upload Response</h2>
          <pre className="json-output">
            {JSON.stringify(uploadedResume, null, 2)}
          </pre>
        </section>
      )}
    </div>
  );
}

export default Resumes;