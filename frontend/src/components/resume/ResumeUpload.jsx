import { useState } from "react";

import { UploadCloud } from "lucide-react";

import { uploadResume } from "../../api/resumeApi";

import LoadingSpinner from "../common/LoadingSpinner";
import ErrorMessage from "../common/ErrorMessage";

function ResumeUpload({onUploadSuccess}) {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const handleSubmit = async (event) => {
        event.preventDefault();

        if (!file) {
            setError("Please select a resume first.");
            return;
        }
        setLoading(true);
        setError("");

        try {
            const result = await uploadResume(file);
            onUploadSuccess?.(result);
        } catch (error) {
            setError(error.response?.data?.detail || error.message || "Resume upload failed.");
        } finally {
            setLoading(false);
        }
};
return (
    <form onSubmit={handleSubmit} className="upload-form">
        <label className="upload-zone">
            <UploadCloud size={32} />
            <h3>Select your resume</h3>
            <p>PDF or DOCX Supported</p>
            <input type="file" accept=".pdf,.doc,.docx" onChange={(e) => {setFile(e.target.files?.[0] || null); setError("");}} />
            {file && (
                <span className="selected-file">
                    {file.name}
                </span>
            )}
        </label>
        <ErrorMessage message={error}/>
        {loading ?(
            <LoadingSpinner text="Uploading Resume..."/>):
            (
                <button type="submit" className="primary-button" disabled={!file}>
                    Upload Resume
                </button>
            )
        }
    </form>
)
}
export default ResumeUpload;