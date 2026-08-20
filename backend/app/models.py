from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=20, description="Full resume text")
    job_description: str = Field(..., min_length=20, description="Target job description text")


class AnalyzeResponse(BaseModel):
    resume_skills: list[str]
    job_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    match_level: str
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    ats_score: float
    uploaded_file_name: Optional[str] = None
    message: str


class AnalysisDocument(BaseModel):
    uploaded_file_name: Optional[str] = None
    resume_text: str
    job_description: str
    resume_skills: list[str]
    job_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    match_level: str
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    ats_score: float
    created_at: Optional[datetime] = None
