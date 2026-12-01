from typing import Literal, Optional
from pydantic import BaseModel, Field

TemplateName = Literal["classic", "modern", "compact"]


class PDFPersonalInfo(BaseModel):
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None


class PDFEducation(BaseModel):
    degree: str
    institution: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade: Optional[str] = None


class PDFExperience(BaseModel):
    job_title: str
    company: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)


class PDFProject(BaseModel):
    name: str
    technologies: list[str] = Field(default_factory=list)
    description: Optional[str] = None
    achievements: list[str] = Field(default_factory=list)


class ResumePDFRequest(BaseModel):
    personal_info: PDFPersonalInfo
    professional_summary: Optional[str] = None
    education: list[PDFEducation] = Field(default_factory=list)
    experience: list[PDFExperience] = Field(default_factory=list)
    projects: list[PDFProject] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    target_role: Optional[str] = None
    template: TemplateName = "classic"