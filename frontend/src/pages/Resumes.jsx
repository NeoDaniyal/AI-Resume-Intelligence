import { useState } from "react";
import { FileText, CheckCircle2, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";
import ResumeUpload from "../components/resume/ResumeUpload";
import { useResumeWorkspace } from "../context/ResumeContext";

function Resumes() {
  const { savedResumes, registerUpload } = useResumeWorkspace();
  const [latestUpload, setLatestUpload] = useState(null);

  const handleSuccess = (result) => {
    setLatestUpload(result);
    registerUpload(result, result?.filename);
  };

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">RESUME VAULT</p>
          <h1>My Resumes</h1>
          <p className="page-subtitle">
            Upload your PDF or DOCX resume to unlock AI skill extraction and job matching.
          </p>
        </div>
      </header>

      <section className="content-card">
        <div className="card-heading">
          <FileText size={22} />
          <div>
            <h2>Upload Resume</h2>
            <p>Your uploaded resumes are saved automatically for instant analysis.</p>
          </div>
        </div>

        <ResumeUpload onUploadSuccess={handleSuccess} />

        {latestUpload && (
          <div className="success-panel">
            <CheckCircle2 size={20} />
            <div>
              <h3>Resume Ready for Analysis</h3>
              <p>
                Selected automatically across Analysis and Job Matching.{" "}
                <Link to="/analysis" style={{ textDecoration: "underline", fontWeight: 600 }}>
                  Run AI Analysis <ArrowRight size={13} style={{ verticalAlign: "middle" }} />
                </Link>
              </p>
            </div>
          </div>
        )}
      </section>

      {savedResumes.length > 0 && (
        <section className="content-card">
          <h2>Recent Uploads ({savedResumes.length})</h2>
          <div className="workflow-list">
            {savedResumes.map((item) => (
              <div key={item.id} className="workflow-item">
                <span className="workflow-number">PDF</span>
                <div>
                  <h3>{item.name}</h3>
                  <p>ID: {item.id} • Uploaded {item.uploadedAt}</p>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

export default Resumes;