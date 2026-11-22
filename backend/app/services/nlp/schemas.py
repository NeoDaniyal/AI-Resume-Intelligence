
from pydantic import BaseModel, Field


class ContactInfo(BaseModel):

    name: str | None = None

    emails: list[str] = Field(
        default_factory=list
    )

    phones: list[str] = Field(
        default_factory=list
    )

    linkedin: list[str] = Field(
        default_factory=list
    )

    github: list[str] = Field(
        default_factory=list
    )


class Education(BaseModel):

    degree: str

    institution: str | None = None

    dates: list[str] = Field(
        default_factory=list
    )


class Experience(BaseModel):

    source_text: str

    dates: list[str] = Field(
        default_factory=list
    )


class Project(BaseModel):

    source_text: str


class Certification(BaseModel):

    name: str


class StructuredResume(BaseModel):

    contact: ContactInfo

    skills: dict[str, list[str]]

    education: list[Education]

    experience: list[Experience]

    projects: list[Project]

    certifications: list[Certification]
