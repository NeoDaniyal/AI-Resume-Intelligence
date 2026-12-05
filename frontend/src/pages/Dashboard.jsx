import {Link} from "react-router-dom";
import {Upload, FileSearch, Target, Sparkles, PencilLine, Download, ArrowRight} from 'lucide-react'

const tools = [
    {
        title: 'Resume Analysis',
        description: 'Extract skills, experience, education, and identify your career profile.',
        icon: FileSearch,
        path: '/analysis',
    },
    {
        title: 'Job Matching',
        description: 'Compare your resume against jobs and identify the missing skills.',
        icon: Target,
        path: '/job-matching',
    },
    {
        title: 'AI  Resume Builder',
        description: 'Create a structured professional resume from scratch using your information.',
        icon: Sparkles,
        path: '/builder',
    },
    {
        title: 'AI Resume Editor',
        description: 'Rewrite, improve and tailor your resume content for target roles.',
        icon: PencilLine,
        path: '/editor',
    },
    {
        title: 'Resume Export',
        description: 'Choose a template and download your formatted PDF resume .',
        icon: Download,
        path: '/export',
    },
]

function Dashboard() {
    return (
        <div className="page-container">
            <header className="page-header">
                <div>
                    <p className="eyebrow">
                        RESUME INTELLIGENCE
                    </p>
                    <h1>Dashboard</h1>
                    <p className="page-subtitle">
                        Analyze your profile, discover career opportunities, and build a strong resume.
                    </p>
                </div>
                <Link to="/resumes" className="primary-button">
                    <Upload size={18} />
                    Upload Resumes
                </Link>
            </header>

            <section className="welcome-card">
                <div className="welcome-content">
                    <span className="welcome-badge">
                        AI CAREER ASSISTANT
                    </span>
                    <h2>Build a resume that represents your skills.</h2>
                    <p>Analyze your experience, find skills gaps, and improve your resume with AI-powered tools to create a compelling resume.</p>
                    <Link to="/resumes" className="welcome-button">
                        Get Started
                        <ArrowRight size={18} />
                    </Link>
                </div>
                <div className="welcome-graphic">
                    <div className="graphic-card">
                        <Sparkles size={30} />
                        <h3>AI-Resume Intelligence</h3>
                        <p>Analysis · Matching · Generation </p>
                    </div>
                </div>
            </section>
            <section className="section-block">
                <div className="section-heading">
                    <div>
                        <h2>AI Tools</h2>
                        <p>Explore all features of the platform.</p>
                    </div>
                </div>
                <div className="tool-grid">
                    {tools.map((tool) => {
                        const Icon = tool.icon;
                        return (
                            <Link to={tool.path} className="tool-card" key={tool.title}>
                                <div className="tool-icon">
                                    <Icon size={22} />
                                </div>
                                <h3>{tool.title}</h3>
                                <p>{tool.description}</p>
                                <span className="tool-link">
                                    Open Tool
                                    <ArrowRight size={16} />
                                </span>
                            </Link>
                        )
                    })}
                </div>
            </section>

            <section className="section-block">
                <div className="section-heading">
                    <div>
                        <h2>Workflow</h2>
                        <p>Recommended process for using the platform</p>
                    </div>
                </div>
                <div className="workflow-list">
                    <div className="workflow-item">
                        <span className="workflow-number">01</span>
                        <div>
                            <h3>Upload your resume</h3>
                            <p>Import a PDF or DOCX file of your resume</p>
                        </div>
                    </div>
                    <div className="workflow-item">
                        <span className="workflow-number">02</span>
                        <div>
                            <h3>Analyze your profile</h3>
                            <p>Discover skills and predicted roles.</p>
                        </div>
                    </div>
                    <div className="workflow-item">
                        <span className="workflow-number">03</span>
                        <div>
                            <h3>Match a job</h3>
                            <p>Evaluate relevance and missing skills.</p>
                        </div>
                    </div>
                    <div className="workflow-item">
                        <span className="workflow-number">04</span>
                        <div>
                            <h3>Improve and export</h3>
                            <p>Refine your resume and download your PDF.</p>
                        </div>
                    </div>
                </div>
            </section>
        </div>
    )
}
export default Dashboard