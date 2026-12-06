from typing import Optional
from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    emails: list[str] = Field(default_factory=list)
    phones: list[str] = Field(default_factory=list)
    linkedin: list[str] = Field(default_factory=list)
    github: list[str] = Field(default_factory=list)
    portfolio: list[str] = Field(default_factory=list)


class Education(BaseModel):
    degree: str
    institution: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    year: Optional[str] = None
    grade: Optional[str] = None
    dates: list[str] = Field(default_factory=list)


class Experience(BaseModel):
    title: Optional[str] = None
    job_title: Optional[str] = None
    company: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)
    source_text: str = ""
    dates: list[str] = Field(default_factory=list)


class Project(BaseModel):
    name: Optional[str] = None
    tech_stack: Optional[str] = None
    technologies: list[str] = Field(default_factory=list)
    description: Optional[str] = None
    achievements: list[str] = Field(default_factory=list)
    source_text: str = ""


class Certification(BaseModel):
    name: str
    issuer: Optional[str] = None
    year: Optional[str] = None


class StructuredResume(BaseModel):
    contact: ContactInfo
    professional_summary: str = ""
    skills: dict[str, list[str]] | list[str] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)

    def to_builder_payload(self, target_role: str = "") -> dict:
        """Convert extracted resume data into the Resume Builder & PDF Export schema."""
        flat_skills = (
            self.skills
            if isinstance(self.skills, list)
            else sorted({s for group in self.skills.values() for s in group}, key=str.lower)
        )

        return {
            "personal_info": {
                "full_name": self.contact.name or "",
                "email": self.contact.emails[0] if self.contact.emails else "",
                "phone": self.contact.phones[0] if self.contact.phones else "",
                "location": self.contact.location or "",
                "linkedin": self.contact.linkedin[0] if self.contact.linkedin else "",
                "github": self.contact.github[0] if self.contact.github else "",
                "portfolio": self.contact.portfolio[0] if self.contact.portfolio else "",
            },
            "professional_summary": self.professional_summary,
            "target_role": target_role,
            "education": [
                {
                    "degree": edu.degree,
                    "institution": edu.institution or "",
                    "start_date": edu.start_date or "",
                    "end_date": edu.end_date or "",
                    "year": edu.year or (edu.dates[0] if edu.dates else ""),
                    "grade": edu.grade or "",
                }
                for edu in self.education
            ],
            "experience": [
                {
                    "title": exp.title or exp.job_title or "Role",
                    "job_title": exp.job_title or exp.title or "Role",
                    "company": exp.company or "",
                    "start_date": exp.start_date or "",
                    "end_date": exp.end_date or "",
                    "description": exp.description or exp.source_text,
                    "responsibilities": exp.responsibilities
                    or ([exp.source_text] if exp.source_text else []),
                }
                for exp in self.experience
            ],
            "projects": [
                {
                    "name": proj.name or "Project",
                    "tech_stack": proj.tech_stack or ", ".join(proj.technologies),
                    "technologies": proj.technologies,
                    "description": proj.description or proj.source_text,
                    "achievements": proj.achievements,
                }
                for proj in self.projects
            ],
            "skills": flat_skills,
            "certifications": [cert.name for cert in self.certifications],
            "achievements": [],
        }