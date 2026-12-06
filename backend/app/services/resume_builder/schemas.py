from typing import Optional
from pydantic import AliasChoices, BaseModel, Field, field_validator

def _clean_str_list(items: list[str] | str | None) -> list[str]:
    if items is None:
        return []
    if isinstance(items, str):
        items = [part.strip() for part in items.split(",")]
    return [str(item).strip() for item in items if str(item).strip()]


class PersonalInfo(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def strip_full_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("full_name cannot be blank.")
        return cleaned


class EducationItem(BaseModel):
    degree: str = Field(min_length=1, max_length=200)
    institution: str = Field(default="Institution", max_length=200)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade: Optional[str] = None

    @field_validator("institution", mode="before")
    @classmethod
    def default_institution(cls, value: Optional[str]) -> str:
        cleaned = (value or "").strip()
        return cleaned or "Institution"




class ExperienceItem(BaseModel):
    job_title: str = Field(
        min_length=1,
        max_length=150,
        validation_alias=AliasChoices("job_title", "title", "role", "position"),
    )
    company: str = Field(default="", max_length=150)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)

    @field_validator("responsibilities", mode="before")
    @classmethod
    def clean_responsibilities(cls, value: list[str] | str | None) -> list[str]:
        if isinstance(value, str):
            return [line.strip() for line in value.splitlines() if line.strip()]
        return _clean_str_list(value)

class ProjectItem(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    technologies: list[str] = Field(default_factory=list)
    description: str = Field(default="", max_length=2000)
    achievements: list[str] = Field(default_factory=list)

    @field_validator("technologies", mode="before")
    @classmethod
    def clean_technologies(cls, value: list[str] | str | None) -> list[str]:
        return _clean_str_list(value)

    @field_validator("achievements", mode="before")
    @classmethod
    def clean_achievements(cls, value: list[str] | str | None) -> list[str]:
        return _clean_str_list(value)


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

    @field_validator("skills", "certifications", "achievements", mode="before")
    @classmethod
    def clean_string_lists(cls, value: list[str] | str | None) -> list[str]:
        return _clean_str_list(value)