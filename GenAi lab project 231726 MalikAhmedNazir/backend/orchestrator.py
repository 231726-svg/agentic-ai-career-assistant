"""
════════════════════════════════════════════════════════════════════
  ORCHESTRATOR AGENT
  Pattern: Multi-Agent Orchestration
════════════════════════════════════════════════════════════════════

The Orchestrator is the central coordinator of the multi-agent system.
It is responsible for:

  1. Receiving the user's request
  2. Dispatching work to all 3 specialist agents CONCURRENTLY
     (using asyncio.gather for parallel execution — faster than sequential)
  3. Collecting all agent outputs
  4. Making a final synthesis LLM call to generate a unified,
     actionable recommendation that weaves all agent insights together
  5. Returning the complete AnalyzeResponse

Architecture:
                    ┌─────────────────────────┐
                    │       ORCHESTRATOR       │
                    └────────────┬────────────┘
                                 │ asyncio.gather()
              ┌──────────────────┼──────────────────┐
              ▼                  ▼                   ▼
    ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
    │   Resume     │   │   Career     │   │  Job Match   │
    │  Analyzer    │   │   Advisor    │   │   Agent      │
    │ (Reflection) │   │ (Planning)   │   │ (Tool Use)   │
    └──────┬───────┘   └──────┬───────┘   └──────┬───────┘
           │                  │                   │
           └──────────────────┼───────────────────┘
                              ▼
                   ┌──────────────────┐
                   │  Final Synthesis │
                   │   (LLM call)     │
                   └──────────────────┘
                              │
                              ▼
                    AnalyzeResponse (JSON)
"""

import asyncio
import time
from backend.agents.resume_analyzer import run_resume_analyzer
from backend.agents.career_advisor import run_career_advisor
from backend.agents.job_matcher import run_job_matcher
from backend.utils.llm_client import generate_text
from backend.models.schemas import AnalyzeRequest, AnalyzeResponse


# ──────────────────────────────────────────────
#  FINAL SYNTHESIS PROMPT
# ──────────────────────────────────────────────

SYNTHESIS_PROMPT = """
You are a senior AI career consultant synthesizing insights from three specialist AI agents.

USER PROFILE:
- Career Interest: {career_interest}
- Resume Quality Score: {resume_score}/100
- Best Job Match: {best_job} ({best_match_pct}% match)
- Timeline to Goal: {timeline}

KEY FINDINGS FROM AGENTS:

📋 RESUME ANALYSIS:
- Top Strengths: {strengths}
- Critical Missing Skills: {missing_skills}
- Top Improvement: {top_improvement}

🗺️ CAREER ROADMAP:
- Short-term (0-6 months): {short_term}
- Key Certifications: {certifications}

💼 JOB MATCHING:
- Top 3 Matches: {top_jobs}
- Recommendation: {job_recommendation}

Now write a COMPREHENSIVE FINAL RECOMMENDATION (250-350 words) that:
1. Opens with an honest assessment of the candidate's current position
2. Highlights their biggest competitive advantage
3. Outlines the single most impactful action they should take THIS WEEK
4. Connects the career roadmap to the job matches (why the plan leads to the roles)
5. Ends with a powerful, specific motivational closing statement

Use professional but warm language. Be specific — name actual skills, roles, and timelines.
Do NOT use bullet points. Write in flowing paragraphs.
"""


# ──────────────────────────────────────────────
#  ORCHESTRATOR ENTRY POINT
# ──────────────────────────────────────────────

async def orchestrate(request: AnalyzeRequest) -> AnalyzeResponse:
    """
    Main orchestrator function.
    
    Runs all 3 agents concurrently using asyncio.gather(),
    then synthesizes a final unified recommendation.
    
    Args:
        request: AnalyzeRequest with resume_text and career_interest
    
    Returns:
        AnalyzeResponse with all agent outputs + final recommendation
    """
    start_time = time.time()

    print(f"\n{'='*60}")
    print(f"[Orchestrator] Starting multi-agent analysis...")
    print(f"[Orchestrator] Career Interest: {request.career_interest}")
    print(f"[Orchestrator] Resume Length: {len(request.resume_text)} chars")
    print(f"{'='*60}")

    # ── CONCURRENT AGENT EXECUTION ─────────────────────────────────
    # All 3 agents run simultaneously using asyncio.gather()
    # This is faster than running them sequentially
    print("[Orchestrator] Dispatching all agents concurrently...")

    resume_result, career_result, job_result = await asyncio.gather(
        run_resume_analyzer(request.resume_text, request.career_interest),
        run_career_advisor(request.resume_text, request.career_interest),
        run_job_matcher(request.resume_text, request.career_interest),
    )

    print("[Orchestrator] All agents completed. Synthesizing final recommendation...")

    # ── FINAL SYNTHESIS ────────────────────────────────────────────
    top_jobs_str = ", ".join([
        f"{m.title} ({m.match_percentage}%)"
        for m in job_result.top_matches[:3]
    ])

    synthesis_prompt = SYNTHESIS_PROMPT.format(
        career_interest=request.career_interest,
        resume_score=resume_result.overall_score,
        best_job=job_result.best_fit_role,
        best_match_pct=job_result.top_matches[0].match_percentage if job_result.top_matches else 0,
        timeline=career_result.estimated_timeline,
        strengths=", ".join(resume_result.strengths[:3]),
        missing_skills=", ".join(resume_result.missing_skills[:4]),
        top_improvement=resume_result.improvement_suggestions[0] if resume_result.improvement_suggestions else "Enhance resume detail",
        short_term="; ".join(career_result.short_term_goals[:2]),
        certifications=", ".join(career_result.recommended_certifications[:3]),
        top_jobs=top_jobs_str,
        job_recommendation=job_result.recommendation_summary[:200]
    )

    final_recommendation = await generate_text(synthesis_prompt)

    elapsed = round(time.time() - start_time, 2)
    print(f"[Orchestrator] Complete in {elapsed}s")

    return AnalyzeResponse(
        resume_analysis=resume_result,
        career_roadmap=career_result,
        job_matches=job_result,
        final_recommendation=final_recommendation,
        processing_time_seconds=elapsed,
        status="success"
    )
