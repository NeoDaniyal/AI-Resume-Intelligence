import { FileText } from "lucide-react";
import { useResumeWorkspace } from "../../context/ResumeContext";

function ActiveResumeSelector() {
  const { savedResumes, activeResumeId, setActiveResumeId } = useResumeWorkspace();

  return (
    <div className="selector-bar">
      <div className="form-group" style={{ marginBottom: 0 }}>
        <label>
          <FileText size={14} style={{ verticalAlign: "middle", marginRight: 6 }} />
          Select Uploaded Resume
        </label>
        {savedResumes.length > 0 ? (
          <select
            value={activeResumeId}
            onChange={(e) => setActiveResumeId(e.target.value)}
          >
            <option value="">-- Choose a resume --</option>
            {savedResumes.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name} ({item.id.slice(-6)} • {item.uploadedAt})
              </option>
            ))}
          </select>
        ) : (
          <input
            value={activeResumeId}
            onChange={(e) => setActiveResumeId(e.target.value)}
            placeholder="Upload a resume in My Resumes or paste Resume ID..."
          />
        )}
      </div>
    </div>
  );
}

export default ActiveResumeSelector;