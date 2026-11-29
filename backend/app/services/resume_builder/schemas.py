from pydantic import BaseModel, Field
from typing import Optional

class PersnalInfo(BaseModel):
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None

class EducationItem(BaseModel):
    degree: str
    institution: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade: Optional[str] = None

class ExperienceItem(BaseModel):
    job_title: str
    company: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)

class ProjectItem(BaseModel):
    name: str
    technologies: list[str] = Field(default_factory=list)
    description: str
    achievements: list[str] = Field(default_factory=list)

class ResumeBuilderRequest(BaseModel):
    personal_info: PersnalInfo
    target_role: str

    education: list[EducationItem] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    job_description: Optional[str] = None
