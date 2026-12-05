import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import Dashboard from "./pages/Dashboard";
import Resumes from "./pages/Resumes";
import Analysis from "./pages/Analysis";
import JobMatching from "./pages/JobMatching";
import ResumeBuilder from "./pages/ResumeBuilder";
import ResumeEditor from "./pages/ResumeEditor";
import ExportResume from "./pages/ExportResume";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/resumes" element={<Resumes />} />
          <Route path="/analysis" element={<Analysis />} />
          <Route path="/job-matching" element={<JobMatching />} />
          <Route path="/builder" element={<ResumeBuilder />} />
          <Route path="/editor" element={<ResumeEditor />} />
          <Route path="/export" element={<ExportResume />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;