"""
Pydantic schemas for request/response models.
Defines the data contracts between frontend, orchestrator, and agents.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ──────────────────────────────────────────────
#  REQUEST MODEL
# ──────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """Input payload sent from the frontend to /analyze endpoint."""
    resume_text: str = Field(
        ...,
        min_length=50,
        description="Full resume text pasted by the user"
    )
    career_interest: str = Field(
        ...,
        min_length=3,
        description="Target career domain or role the user is interested in"
    )


# ──────────────────────────────────────────────
#  INDIVIDUAL AGENT RESULT MODELS
# ──────────────────────────────────────────────

class ResumeAnalysisResult(BaseModel):
    """Output schema for the Resume Analyzer Agent (Reflection Pattern)."""
    identified_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    improvement_suggestions: list[str] = Field(default_factory=list)
    overall_score: int = Field(default=0, ge=0, le=100, description="Resume quality score 0-100")
    reflection_notes: str = Field(default="", description="Agent's self-critique reasoning")


class CareerRoadmapResult(BaseModel):
    """Output schema for the Career Advisor Agent (Planning Pattern)."""
    short_term_goals: list[str] = Field(default_factory=list, description="0–6 months")
    mid_term_goals: list[str] = Field(default_factory=list, description="6–18 months")
    long_term_goals: list[str] = Field(default_factory=list, description="18+ months")
    recommended_certifications: list[str] = Field(default_factory=list)
    learning_path: list[str] = Field(default_factory=list)
    estimated_timeline: str = Field(default="")
    planning_rationale: str = Field(default="", description="Agent's planning reasoning")


class JobMatch(BaseModel):
    """Represents a single matched job role."""
    title: str
    match_percentage: int = Field(ge=0, le=100)
    required_skills: list[str]
    matching_skills: list[str]
    missing_skills: list[str]
    description: str


class JobMatchResult(BaseModel):
    """Output schema for the Job Matcher Agent (Tool Use Pattern)."""
    top_matches: list[JobMatch] = Field(default_factory=list)
    best_fit_role: str = Field(default="")
    tools_used: list[str] = Field(default_factory=list, description="Tools the agent invoked")
    recommendation_summary: str = Field(default="")


# ──────────────────────────────────────────────
#  ORCHESTRATOR RESPONSE MODEL
# ──────────────────────────────────────────────

class AnalyzeResponse(BaseModel):
    """Final synthesized response returned by the orchestrator."""
    resume_analysis: ResumeAnalysisResult
    career_roadmap: CareerRoadmapResult
    job_matches: JobMatchResult
    final_recommendation: str = Field(description="Synthesized recommendation from the orchestrator")
    processing_time_seconds: float = Field(default=0.0)
    status: str = Field(default="success")


class ErrorResponse(BaseModel):
    """Error response schema."""
    status: str = "error"
    message: str
    detail: Optional[str] = None
