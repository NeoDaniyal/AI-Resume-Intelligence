from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator

RewriteStyle = Literal[
    "professional",
    "concise",
    "action_oriented",
    "ats_optimized",
    "job_tailored",
]


class ResumeRewriteRequest(BaseModel):
    text: str = Field(min_length=5, max_length=10000)
    section: Optional[str] = None
    target_role: Optional[str] = None
    job_description: Optional[str] = Field(default=None, max_length=30000)
    style: RewriteStyle = "professional"
    number_of_variants: int = Field(default=2, ge=1, le=3)

    @field_validator("text")
    @classmethod
    def validate_non_blank_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise ValueError("Resume text must contain at least 5 non-whitespace characters.")
        return cleaned

    @field_validator("section", "target_role", "job_description", mode="before")
    @classmethod
    def strip_optional_strings(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None

    @model_validator(mode="after")
    def validate_job_tailored_requirements(self) -> "ResumeRewriteRequest":
        if self.style == "job_tailored" and not self.job_description:
            raise ValueError(
                "job_description is required when style is set to 'job_tailored'."
            )
        return self


class RewriteVariant(BaseModel):
    text: str
    explanation: str = ""
    changes_made: list[str] = Field(default_factory=list)


class ResumeRewriteResponse(BaseModel):
    original_text: str
    rewritten_text: str
    variants: list[RewriteVariant] = Field(default_factory=list)
    style: RewriteStyle
    warnings: list[str] = Field(default_factory=list)