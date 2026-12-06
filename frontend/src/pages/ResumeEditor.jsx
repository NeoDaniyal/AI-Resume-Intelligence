import { useState } from "react";
import { Sparkles, Copy, Check } from "lucide-react";
import { rewriteResume } from "../api/editorApi";
import { useResumeWorkspace } from "../context/ResumeContext";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

function ResumeEditor() {
  const {
    resumeDraft,
    editorResult: result,
    setEditorResult: setResult,
  } = useResumeWorkspace();

  const [text, setText] = useState("");
  const [style, setStyle] = useState("professional");
  const [targetRole, setTargetRole] = useState(resumeDraft?.target_role || "");
  const [jobDescription, setJobDescription] = useState("");
  const [copiedIdx, setCopiedIdx] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleRewrite = async () => {
    if (text.trim().length < 5) {
      setError("Enter at least 5 characters.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const response = await rewriteResume({
        text,
        style,
        target_role: targetRole.trim() || null,
        job_description: jobDescription.trim() || null,
        number_of_variants: 2,
      });
      setResult(response);
    } catch (err) {
      setError(err.response?.data?.detail || "Resume rewriting failed.");
    } finally {
      setLoading(false);
    }
  };

  const copyText = (content, idx) => {
    navigator.clipboard.writeText(content);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1800);
  };

  const rawVariants =
    result?.rewritten_variants ||
    result?.variants ||
    (result?.rewritten_text ? [{ text: result.rewritten_text }] : []);

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <p className="eyebrow">AI WRITING STUDIO</p>
          <h1>AI Resume Editor</h1>
          <p className="page-subtitle">
            Transform weak bullet points into high-impact, ATS-ready achievements.
          </p>
        </div>
      </header>

      <div className="studio-split">
        <section className="content-card">
          <h2>Original Bullet or Section</h2>
          <div className="form-group">
            <label>Content to Improve</label>
            <textarea
              rows={6}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="e.g. Worked on backend APIs and improved database queries for the app."
            />
          </div>

          <div className="form-grid-2">
            <div className="form-group">
              <label>Tone & Style</label>
              <select value={style} onChange={(e) => setStyle(e.target.value)}>
                <option value="professional">Professional</option>
                <option value="concise">Concise</option>
                <option value="action_oriented">Action-Oriented</option>
                <option value="ats_optimized">ATS-Optimized</option>
                <option value="job_tailored">Job-Tailored</option>
              </select>
            </div>
            <div className="form-group">
              <label>Target Role</label>
              <input
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                placeholder="e.g. Full-Stack Developer"
              />
            </div>
          </div>

          <div className="form-group">
            <label>Target Job Description (Optional)</label>
            <textarea
              rows={4}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste job requirements to tailor keywords..."
            />
          </div>

          <button className="primary-button" onClick={handleRewrite} disabled={loading}>
            <Sparkles size={16} />
            Rewrite Content
          </button>
        </section>

        <div className="variants-column">
          <ErrorMessage message={error} />
          {loading && <LoadingSpinner text="Generating polished variants..." />}

          {rawVariants.length > 0 ? (
            rawVariants.map((variant, idx) => {
              const content =
                typeof variant === "string"
                  ? variant
                  : variant.text || JSON.stringify(variant);
              return (
                <section key={idx} className="content-card variant-card">
                  <div className="variant-top">
                    <span className="welcome-badge blue-badge">OPTION 0{idx + 1}</span>
                    <button
                      type="button"
                      className="secondary-button compact-btn"
                      onClick={() => copyText(content, idx)}
                    >
                      {copiedIdx === idx ? <Check size={14} /> : <Copy size={14} />}
                      {copiedIdx === idx ? "Copied" : "Copy"}
                    </button>
                  </div>
                  <p className="variant-body">{content}</p>
                </section>
              );
            })
          ) : (
            !loading && (
              <div className="empty-state">
                <h3>AI Suggestions Appear Here</h3>
                <p>Enter your bullet point on the left and choose a rewrite style.</p>
              </div>
            )
          )}
        </div>
      </div>
    </div>
  );
}

export default ResumeEditor;