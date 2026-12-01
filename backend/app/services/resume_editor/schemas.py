from typing import Literal, Optional
from pydantic import BaseModel, Field

RewriteStyle = Literal[
    "professional",
    "concise",
    "action_oriented",
    "ats_optimized",
    "job_tailored",
]

class  ResumeRewriteRequest(BaseModel):
    text: str = Field(min_length=5, max_length=10000)
    section: Optional[str]=None
    target_role: Optional[str]=None
    job_description: Optional[str]= Field(default=None, max_length=30000)
    style: RewriteStyle="professional"
    number_of_variants: int=Field(default=2, ge=1, le=3)

class RewriteVariant(BaseModel):
    text:str
    explanation: str
    changes_made: list[str] = Field(default_factory=list)

class ResumeRewriteResponse(BaseModel):
    original_text: str
    rewritten_text: str
    variants: list[RewriteVariant] = Field(default_factory=list)
    style:str
    warnings: list[str]=Field(default_factory=list)