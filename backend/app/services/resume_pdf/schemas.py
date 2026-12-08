from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

TemplateName = Literal["classic", "modern", "compact"]


def _clean_str_list(items: list[str] | str | None) -> list[str]:
    if items is None:
        return []
    if isinstance(items, str):
        items = [part.strip() for part in items.split(",")]
    return [str(item).strip() for item in items if str(item).strip()]


class PDFPersonalInfo(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("full_name cannot be blank.")
        return cleaned


class PDFEducation(BaseModel):
    degree: str = Field(min_length=1, max_length=200)
    institution: str = Field(default="", max_length=200)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade: Optional[str] = None


class PDFExperience(BaseModel):
    job_title: str = Field(min_length=1, max_length=150)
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


class PDFProject(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    technologies: list[str] = Field(default_factory=list)
    description: Optional[str] = None
    achievements: list[str] = Field(default_factory=list)

    @field_validator("technologies", "achievements", mode="before")
    @classmethod
    def clean_project_lists(cls, value: list[str] | str | None) -> list[str]:
        return _clean_str_list(value)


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

    @field_validator("template", mode="before")
    @classmethod
    def normalize_template(cls, value: str | None) -> str:
        if not value or not str(value).strip():
            return "classic"
        return str(value).strip().lower()

    @field_validator("certifications", mode="before")
    @classmethod
    def normalize_certifications(cls, value: list | str | None) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            return _clean_str_list(value)
        cleaned: list[str] = []
        for item in value:
            if isinstance(item, dict):
                name = str(item.get("name", "")).strip()
                if name:
                    cleaned.append(name)
            elif hasattr(item, "name"):
                name = str(getattr(item, "name", "")).strip()
                if name:
                    cleaned.append(name)
            elif str(item).strip():
                cleaned.append(str(item).strip())
        return cleaned

    @field_validator("skills", "achievements", mode="before")
    @classmethod
    def clean_string_lists(cls, value: list[str] | str | None) -> list[str]:
        return _clean_str_list(value)

from typing import Literal, Optional
from pydantic import BaseModel, Field


class CustomLayoutConfig(BaseModel):
    layout_type: Literal["single_column", "two_column_left", "two_column_right"] = "single_column"
    accent_color: str = Field(default="#1D4ED8", pattern=r"^#[0-9A-Fa-f]{6}$")
    sidebar_bg: str = Field(default="#F1F5F9", pattern=r"^#[0-9A-Fa-f]{6}$")
    header_style: Literal["centered", "left_accent", "banner"] = "left_accent"
    section_style: Literal["underline", "tinted_bar", "uppercase_minimal"] = "underline"
    skill_style: Literal["pills", "comma_list", "bullets"] = "comma_list"
    font_family: Literal["Helvetica", "Times-Roman"] = "Helvetica"
    sidebar_sections: list[str] = Field(
        default_factory=lambda: ["skills", "education", "certifications"]
    )
    main_sections: list[str] = Field(
        default_factory=lambda: ["summary", "experience", "projects", "achievements"]
    )


class CustomResumePDFRequest(ResumePDFRequest):
    custom_layout: CustomLayoutConfig