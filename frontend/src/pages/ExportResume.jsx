import { useState } from "react";

import { exportResumePDF } from "../api/pdfApi";

import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

const exampleResume = {
    personal_info: {
        full_name: "Alex Johnson",
        email: "alex@example.com",
        phone: "+91 9876543210",
        location: "Pune, India",
        linkedin: null,
        github: null,
        portfolio: null
    },
    professional_summary:
        "Computer Science graduate focused on data science and machine learning.",
    education: [],
    experience: [],
    projects: [],
    skills: [
        "Python",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "Machine Learning"
    ],
    certifications: [],
    achievements: [],
    target_role: "Data Scientist",
    template: "classic"
};

function ExportResume() {
    const [jsonInput, setJsonInput] = useState(
        JSON.stringify(exampleResume, null, 2)
    );

    const [loading, setLoading] = useState(false);

    const [error, setError] = useState("");

    const handleExport = async () => {
        setLoading(true);
        setError("");

        try {
            const resumeData = JSON.parse(jsonInput);

            const pdfBlob = await exportResumePDF(resumeData);

            const url = window.URL.createObjectURL(pdfBlob);

            const link = document.createElement("a");

            link.href = url;
            link.download = "professional_resume.pdf";

            document.body.appendChild(link);

            link.click();

            link.remove();

            window.URL.revokeObjectURL(url);

        } catch (error) {
            let detail = error.message || "PDF export failed.";
            if (error.response?.data instanceof Blob) {
                try {
                    const text = await error.response.data.text();
                    const parsed = JSON.parse(text);
                    detail = parsed.detail || detail;
                } catch {

                }
            } else if (error.response?.data?.detail) {
                detail = error.response.data.detail;
            }
            setError(detail);
        }
        finally {
            setLoading(false);
        }
    };

    return (
        <div className="page-container">

            <header className="page-header">
                <div>
                    <p className="eyebrow">DOCUMENT EXPORT</p>

                    <h1>Resume Export</h1>

                    <p className="page-subtitle">
                        Format your resume and download a PDF.
                    </p>
                </div>
            </header>

            <section className="content-card">

                <div className="form-group">
                    <label>Resume Data</label>

                    <textarea
                        rows={24}
                        className="code-input"
                        value={jsonInput}
                        onChange={(event) =>
                            setJsonInput(event.target.value)
                        }
                    />
                </div>

                <div className="form-group">
                    <label>Template</label>

                    <p className="helper-text">
                        Change the template field inside the JSON:
                        classic, modern, or compact.
                    </p>
                </div>

                <button
                    className="primary-button"
                    onClick={handleExport}
                    disabled={loading}
                >
                    Download PDF
                </button>
            </section>

            <ErrorMessage message={error} />

            {loading && (
                <LoadingSpinner text="Generating PDF..." />
            )}

        </div>
    );
}

export default ExportResume;