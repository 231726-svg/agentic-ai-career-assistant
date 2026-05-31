"""
════════════════════════════════════════════════════════════════════
  AGENT 1: Resume Analyzer Agent
  Design Pattern: REFLECTION PATTERN
════════════════════════════════════════════════════════════════════

The Reflection Pattern works in two passes:
  Pass 1 (Generate)  → Produce an initial analysis of the resume
  Pass 2 (Reflect)   → Critique the initial analysis, identify what
                        was missed or could be improved, then output
                        a refined, higher-quality result

This mimics how a senior HR professional would review their own
draft before finalising it — catching blind spots and adding nuance.

Flow:
  resume_text
       │
       ▼
  [Pass 1: Initial Analysis]
       │
       ▼
  initial_analysis (raw text)
       │
       ▼
  [Pass 2: Self-Reflection & Refinement]
       │
       ▼
  ResumeAnalysisResult (structured)
"""

import json
import re
from backend.utils.llm_client import generate_text
from backend.models.schemas import ResumeAnalysisResult


# ──────────────────────────────────────────────
#  PASS 1: INITIAL ANALYSIS PROMPT
# ──────────────────────────────────────────────

INITIAL_ANALYSIS_PROMPT = """
You are a senior HR professional and resume expert with 15+ years of experience.

Analyze the following resume and provide a detailed initial assessment.

RESUME TEXT:
{resume_text}

Provide your analysis covering:
1. Skills you identified (technical + soft skills)
2. Obvious weaknesses or gaps
3. Strengths of this resume
4. Key missing skills for modern job market
5. Initial improvement suggestions

Be thorough but note this is a DRAFT analysis — you will refine it.

Write your analysis in clear, structured paragraphs.
"""


# ──────────────────────────────────────────────
#  PASS 2: REFLECTION & REFINEMENT PROMPT
# ──────────────────────────────────────────────

REFLECTION_PROMPT = """
You are a senior HR expert reviewing your own resume analysis for quality.

ORIGINAL RESUME:
{resume_text}

YOUR INITIAL ANALYSIS:
{initial_analysis}

Now REFLECT on your initial analysis:
- Did you miss any important skills?
- Were any weaknesses overstated or understated?  
- Are the improvement suggestions actionable enough?
- What would truly make this candidate stand out?

After reflection, produce a FINAL structured JSON output:

{{
  "identified_skills": ["skill1", "skill2", ...],
  "missing_skills": ["skill1", "skill2", ...],
  "weaknesses": ["weakness1", "weakness2", ...],
  "strengths": ["strength1", "strength2", ...],
  "improvement_suggestions": ["suggestion1", "suggestion2", ...],
  "overall_score": <integer 0-100>,
  "reflection_notes": "<brief note on what you caught in reflection that initial analysis missed>"
}}

Return ONLY the JSON object, no markdown, no explanation.
"""


# ──────────────────────────────────────────────
#  AGENT ENTRY POINT
# ──────────────────────────────────────────────

async def run_resume_analyzer(resume_text: str, career_interest: str) -> ResumeAnalysisResult:
    """
    Runs the Resume Analyzer Agent using the Reflection Pattern.
    
    Args:
        resume_text: The raw resume text from the user
        career_interest: The user's target career domain (used for context)
    
    Returns:
        ResumeAnalysisResult with structured analysis
    """

    # ── Pass 1: Generate initial analysis ──────────────────────────
    print("[ResumeAnalyzer] Pass 1: Generating initial analysis...")
    initial_prompt = INITIAL_ANALYSIS_PROMPT.format(resume_text=resume_text)
    initial_analysis = await generate_text(initial_prompt)

    # ── Pass 2: Reflect and refine ─────────────────────────────────
    print("[ResumeAnalyzer] Pass 2: Reflecting and refining...")
    reflection_prompt = REFLECTION_PROMPT.format(
        resume_text=resume_text,
        initial_analysis=initial_analysis
    )
    refined_output = await generate_text(reflection_prompt)

    # ── Parse JSON output ─────────────────────────────────────────
    result = _parse_resume_result(refined_output)
    print(f"[ResumeAnalyzer] Complete. Score: {result.overall_score}/100")
    return result


def _parse_resume_result(raw_output: str) -> ResumeAnalysisResult:
    """
    Safely parse the LLM JSON output into a ResumeAnalysisResult.
    Falls back to defaults if JSON parsing fails.
    """
    try:
        # Strip any accidental markdown code fences
        cleaned = re.sub(r"```(?:json)?", "", raw_output).strip()
        # Extract JSON object
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            data = json.loads(match.group())
            return ResumeAnalysisResult(**data)
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        print(f"[ResumeAnalyzer] JSON parse warning: {e}. Using raw output.")

    # Fallback: return partial result with raw text as reflection notes
    return ResumeAnalysisResult(
        identified_skills=[],
        missing_skills=[],
        weaknesses=["Could not parse structured output"],
        strengths=[],
        improvement_suggestions=["Please retry with a more detailed resume"],
        overall_score=0,
        reflection_notes=raw_output[:500]
    )
