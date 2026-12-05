import { useState } from "react";
import {analyzeResume, getStructuredAnalysis,} from "../api/analysisApi";
import ResultViewer from "../components/common/ResultViewer";
import ErrorMessage from "../components/common/ErrorMessage";
import LoadingSpinner from "../components/common/LoadingSpinner";

function Analysis() {
    const [resumeId, setResumeId] = useState("")
    const [analysis, setAnalysis] = useState(null)
    const [structured, setStructured] = useState(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState("")

    const runAnalysis = async () => {
        if (!resumeId.trim()) {
            setError("Enter a ResumeID")
            return
        }
        setLoading(true)
        setError("")

        setAnalysis(null)
        setStructured(null)

        try {
            const result = await analyzeResume(resumeId)
            setAnalysis(result)
        } catch (error) {
            setError(error.response?.data?.detail || "Resume analysis failed.")
        } finally{
            setLoading(false)
        }
    }
    const runStructuredAnalysis = async ()=> {
        if (!resumeId.trim()) {
            setError("Enter a resume ID.")
            return;
        }
        setLoading(true)
        setError("")
        try {
            const result = await getStructuredAnalysis(resumeId)
            setStructured(result)
        } catch (error) {
            setError(error.response?.data?.detail || "Structured analysis failed.")
        } finally{
            setLoading(false);
        }
    }
    return(
        <div className="page-container">
            <header className="page-header">
                <div>
                    <p className="eyebrow">NLP & MACHINE LEARNING</p>
                    <h1>Resume Analysis</h1>
                    <p className="page-subtitle">Analyze resume content and extract structured information.</p>
                </div>
            </header>
            <section className="content-card">
                <h2>Analyze Resume</h2>
                <div className="form-group">
                    <label htmlFor="">ResumeID</label>

                    <input value={resumeId} onChange={(event) => setResumeId(event.target.value)} placeholder="Enter uploaded Resume ID" />
                </div>

                <div className="button-row">
                    <button className="primary-button" onClick={runAnalysis} disabled={loading}>Run NLP Analysis</button>
                    <button className="secondary-button" onClick={runStructuredAnalysis} disabled={loading}>Extract Structured Data</button>
                </div>
            <ErrorMessage  message={error}/>
            {loading && (
                <LoadingSpinner text="Analyzing resume..."/>
            )}
            </section>
            <ResultViewer title="NLP Analysis Results" data={analysis}/>
            <ResultViewer title="Structured Extraction Result" data={structured}/>

        </div>
    )

}
export default Analysis