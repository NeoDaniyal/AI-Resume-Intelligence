import { NavLink } from "react-router-dom";
import {LayoutDashboard, FileText, ChartNoAxesCombined, Target, Sparkles, PencilLine, Download} from 'lucide-react'

const navigation = [
    {label: 'Dashboard', path: '/', icon: LayoutDashboard},
    {label: 'My Resume', path: '/resumes', icon: FileText},
    {label: 'Analysis', path: '/analysis', icon: ChartNoAxesCombined},
    {label: 'Job Matching', path: '/job-matching', icon: Target},
    {label: 'AI Resume Builder', path: '/builder', icon: Sparkles},
    {label: 'AI Resume Editor', path: '/editor', icon: PencilLine},
    {label: 'Export Resume', path: '/export', icon: Download},
]

function Sidebar() {
    return (
        <aside className="sidebar">
            <div className="sidebar-brand">
                <div className="brand-icon">
                    <Sparkles size={22} />
                </div>
                <div>
                    <h2>ResumeAI</h2>
                    <span>Intelligent Platform</span>
                </div>
            </div>
            <nav className="sidebar-nav">
                {navigation.map((item) =>{
                    const Icon = item.icon;
                    return (
                        <NavLink key={item.path} to={item.path} end={item.path === "/"} className={({isActive}) => isActive ? "nav-item active" : "nav-item"}>
                            <Icon size={20} />
                            <span>{item.label}</span>
                        </NavLink>
                    )
                })}
            </nav>
            <div className="sidebar-footer">
                <div className="sidebar-footer-icon">
                    <Sparkles size={16} />
                </div>
                <p>AI-powered Resume Platform</p>
            </div>
        </aside>
    )
}
export default Sidebar