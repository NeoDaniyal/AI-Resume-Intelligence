from typing import Optional
from pydantic import BaseModel, Field


class PersonalInfo(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None


class EducationItem(BaseModel):
    degree: str = Field(min_length=1, max_length=200)
    institution: str = Field(min_length=1, max_length=200)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade: Optional[str] = None


class ExperienceItem(BaseModel):
    job_title: str = Field(min_length=1, max_length=150)
    company: str = Field(min_length=1, max_length=150)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)


class ProjectItem(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    technologies: list[str] = Field(default_factory=list)
    description: str = Field(min_length=1, max_length=2000)
    achievements: list[str] = Field(default_factory=list)


class ResumeBuilderRequest(BaseModel):
    personal_info: PersonalInfo
    target_role: str = Field(min_length=1, max_length=150)

    education: list[EducationItem] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    job_description: Optional[str] = Field(default=None, max_length=30000)