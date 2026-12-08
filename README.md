# AI-Resume-Intelligence

An end-to-end, local-first AI Resume Intelligence & Career Optimization Platform built with **FastAPI**, **React (Vite)**, **MongoDB**, **Scikit-learn**, **ReportLab**, and **Ollama**.

Unlike cloud-dependent resume wrappers, **AI-Resume-Intelligence** runs 100% locally with zero paid API keys—combining deterministic NLP/ML scoring pipelines with local LLM inference for resume parsing, ATS skill-gap diagnostics, role prediction, AI bullet rewriting, reference-photo layout cloning, and print-ready A4 PDF generation.

---

## Application Screenshots

### 1. Intelligence Dashboard
Central workspace providing quick access to resume analysis, job matching, AI generation, bullet rewriting, and PDF export tools.
![ResumeAI Dashboard](docs/screenshots/dashboard.png)

### 2. Resume Vault & Multi-Format Upload
Upload `.pdf` or `.docx` resumes with automatic MongoDB persistence and instant history tracking.
![My Resumes Upload](docs/screenshots/my-resumes.png)

### 3. NLP & Structured Resume Analysis
Extracts candidate skills, entities, and structured metadata from uploaded resumes.
![Resume Analysis](docs/screenshots/resume-analysis.png)

### 4. Job Matching & ATS Skill-Gap Scanner
Benchmarks candidate profiles against target career tracks with match percentages and job description keyword gap diagnostics.
![Job Matching & Skill Gap](docs/screenshots/job-matching.png)

### 5. AI Resume Builder & Live A4 Preview
Section-by-section resume builder powered by local Ollama generation with real-time A4 template switching (`Classic`, `Modern`, `Compact`, `Custom`).
![AI Resume Builder](docs/screenshots/resume-builder.png)

### 6. AI Resume Editor & Bullet Rewriter
Rewrites bullet points across 5 targeted styles (`Professional`, `Concise`, `Action Oriented`, `ATS Optimized`, `Job Tailored`) while preserving factual metrics.
![AI Resume Editor](docs/screenshots/resume-editor.png)

### 7. Document Studio, Reference Layout Cloning & PDF Export
Switch between built-in ATS templates or upload a reference resume screenshot to clone its column structure, accent color, header style, and typography into a print-ready PDF.
![Export Resume & Custom Layout](docs/screenshots/export-resume.png)

---

## Core Features

- **Multi-Format Resume Extraction (`PyMuPDF` & `python-docx`):** Parses uploaded `.pdf` and `.docx` resumes, cleans raw text, and extracts structured candidate metadata (contact details, skills, education, experience, and projects).
- **ML Job Role Prediction & Semantic Matching:** Classifies candidate profiles into target career tracks and computes semantic similarity + keyword coverage scores against pasted job descriptions.
- **ATS Skill-Gap Diagnostics & One-Click Fix:** Identifies matched keywords, missing target keywords, and differentiator skills—allowing one-click import of missing skills directly into the Resume Builder draft.
- **AI Resume Builder (`Ollama` + Deterministic Fallback):** Generates impact-driven professional summaries and skill lists tailored to the user's target role, backed by streaming token accumulation and an automatic deterministic fallback for CPU reliability.
- **AI Resume Editor & Rewriter:** Rewrites resume bullets across 5 distinct modes (`professional`, `concise`, `action_oriented`, `ats_optimized`, `job_tailored`) with factual/numerical consistency checks to prevent hallucinated metrics.
- **Custom Layout Cloning & Print-Ready PDF Export (`ReportLab`):**
  - **3 Built-in ATS Templates:** Classic Executive, Modern Minimal, and Compact Technical.
  - **Reference Photo Layout Extractor:** Upload a screenshot/photo of any resume design to extract its column structure, accent hex color, header style, and typography via Ollama Vision (with a Pillow pixel-analysis fallback), preview it live on an A4 canvas, and export a selectable-text PDF.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2, HTTPX |
| **Database** | MongoDB (Motor / PyMongo) |
| **AI & ML Engine** | Ollama (Local LLM & Vision), Scikit-learn, NumPy, Pandas, NLTK / spaCy |
| **Document & Vision** | ReportLab, PyMuPDF (`fitz`), python-docx, Pillow (`PIL`) |
| **Frontend** | React 18, Vite, React Router v6, Axios, Lucide React |

---

## Project Structure

```text
AI-Resume-Intelligence/
├── docs/
│   └── screenshots/                     # Application UI screenshots for README
│       ├── dashboard.png
│       ├── my-resumes.png
│       ├── resume-analysis.png
│       ├── job-matching.png
│       ├── resume-builder.png
│       ├── resume-editor.png
│       └── export-resume.png
├── backend/
│   ├── app/
│   │   ├── main.py                        # FastAPI entry point, CORS & router registration
│   │   ├── config.py                      # Environment & Ollama model configuration
│   │   ├── database.py                    # MongoDB connection setup
│   │   ├── routes/
│   │   │   ├── resumes.py                 # Upload, NLP & structured extraction endpoints
│   │   │   ├── job_matching.py            # Role prediction & JD gap analysis routes
│   │   │   ├── resume_builder.py          # AI summary & full resume generation routes
│   │   │   ├── resume_editor.py           # 5-mode AI bullet rewriter routes
│   │   │   └── resume_pdf.py              # Built-in & custom layout PDF export routes
│   │   └── services/
│   │       ├── resume_builder/
│   │       │   ├── llm_service.py         # Streaming Ollama client & JSON parser
│   │       │   └── resume_generator.py    # Resume generation + timeout fallback
│   │       ├── resume_editor/             # Prompt templates, rewriter & numeric validator
│   │       └── resume_pdf/
│   │           ├── pdf_generator.py       # Classic, Modern & Compact ReportLab renderers
│   │           ├── custom_pdf_generator.py# Multi-column & custom style ReportLab engine
│   │           └── vision_template_extractor.py # Ollama Vision + Pillow layout detector
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── api/                           # Modular Axios clients (resume, analysis, matching, builder, editor, pdf)
│   │   ├── components/
│   │   │   ├── layout/                    # Persistent sidebar & AppLayout
│   │   │   ├── common/                    # LoadingSpinner, ErrorMessage, EmptyState
│   │   │   └── resume/                    # LiveResumePreview, ActiveResumeSelector, ResumeUpload
│   │   ├── context/
│   │   │   └── ResumeContext.jsx          # Shared workspace state across all studio tools
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Resumes.jsx
│   │   │   ├── Analysis.jsx
│   │   │   ├── JobMatching.jsx
│   │   │   ├── ResumeBuilder.jsx
│   │   │   ├── ResumeEditor.jsx
│   │   │   └── ExportResume.jsx
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── .env
└── README.md


# Local Machine Setup Guide — AI-Resume-Intelligence

This guide walks through setting up and running **AI-Resume-Intelligence** locally on Windows, macOS, or Linux with zero paid API keys.

---

## 1. Prerequisites

Install the following tools on your machine before cloning the project:

| Requirement | Recommended Version | Verification Command |
| :--- | :--- | :--- |
| **Git** | `2.40+` | `git --version` |
| **Python** | `3.11` – `3.13` | `python --version` |
| **Node.js & npm** | Node `18.x` or `20.x` | `node -v && npm -v` |
| **MongoDB** | Community Server `7.0+` (or Atlas URI) | `mongosh --version` |
| **Ollama** | `0.6.0` or newer | `ollama --version` |

---

## 2. Clone the Repository

```bash
git clone [https://github.com/](https://github.com/)<your-username>/AI-Resume-Intelligence.git
cd AI-Resume-Intelligence