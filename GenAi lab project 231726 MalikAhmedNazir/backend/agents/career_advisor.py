"""
════════════════════════════════════════════════════════════════════
  AGENT 2: Career Advisor Agent
  Design Pattern: PLANNING PATTERN
════════════════════════════════════════════════════════════════════

The Planning Pattern decomposes a complex, long-horizon goal into
an ordered sequence of concrete, actionable steps.

Instead of giving a generic answer, the agent:
  Step 1 (Decompose)  → Understand the gap between current state
                         and the career goal
  Step 2 (Sequence)   → Order milestones by dependency and timeline
  Step 3 (Synthesize) → Output a structured, prioritised roadmap

This is analogous to how a career coach would build a development
plan — starting from where you ARE, targeting where you WANT to be,
and charting the shortest viable path between them.

Flow:
  (resume_skills, career_interest)
           │
           ▼
  [Step 1: Gap Decomposition]
           │
           ▼
  gap_analysis (text)
           │
           ▼
  [Step 2: Milestone Sequencing]
           │
           ▼
  [Step 3: Roadmap Synthesis → JSON]
           │
           ▼
  CareerRoadmapResult (structured)
"""

import json
import re
from backend.utils.llm_client import generate_text
from backend.models.schemas import CareerRoadmapResult


# ──────────────────────────────────────────────
#  STEP 1: GAP DECOMPOSITION PROMPT
# ──────────────────────────────────────────────

DECOMPOSE_PROMPT = """
You are an expert career coach with deep knowledge across tech, business, and creative fields.

A candidate wants to pursue a career in: {career_interest}

Their current resume shows:
{resume_text}

STEP 1 — DECOMPOSE THE GOAL:
Identify:
1. What skills/experience the candidate already has relevant to this career
2. What critical gaps exist between their current profile and the target role
3. The most important prerequisite knowledge they need to acquire
4. Any transferable skills that give them an advantage

Think deeply about the SHORTEST viable path from where they are to where they want to be.
"""


# ──────────────────────────────────────────────
#  STEP 2 + 3: ROADMAP SYNTHESIS PROMPT
# ──────────────────────────────────────────────

ROADMAP_PROMPT = """
You are an expert career coach building a structured career roadmap.

CAREER TARGET: {career_interest}

GAP ANALYSIS:
{gap_analysis}

STEP 2 — SEQUENCE MILESTONES:
Organise the learning and development steps into a logical, dependency-aware sequence.

STEP 3 — SYNTHESIZE ROADMAP:
Output a detailed, actionable career roadmap as JSON:

{{
  "short_term_goals": [
    "Goal 1 (Month 1-2): ...",
    "Goal 2 (Month 2-4): ...",
    "Goal 3 (Month 4-6): ..."
  ],
  "mid_term_goals": [
    "Goal 1 (Month 6-9): ...",
    "Goal 2 (Month 9-12): ...",
    "Goal 3 (Month 12-18): ..."
  ],
  "long_term_goals": [
    "Goal 1 (Month 18-24): ...",
    "Goal 2 (Year 2-3): ...",
    "Goal 3 (Year 3+): ..."
  ],
  "recommended_certifications": [
    "Certification Name — Provider — Why it matters",
    ...
  ],
  "learning_path": [
    "Step 1: ...",
    "Step 2: ...",
    ...
  ],
  "estimated_timeline": "X months to become job-ready as a [role]",
  "planning_rationale": "Brief explanation of why this sequence was chosen"
}}

Be specific, realistic, and encouraging. Include actual certification names and platforms.
Return ONLY the JSON object, no markdown, no explanation.
"""


# ──────────────────────────────────────────────
#  AGENT ENTRY POINT
# ──────────────────────────────────────────────

async def run_career_advisor(resume_text: str, career_interest: str) -> CareerRoadmapResult:
    """
    Runs the Career Advisor Agent using the Planning Pattern.
    
    Args:
        resume_text: Raw resume text for skill extraction
        career_interest: The user's target career domain
    
    Returns:
        CareerRoadmapResult with short/mid/long-term roadmap
    """

    # ── Step 1: Decompose the goal ─────────────────────────────────
    print("[CareerAdvisor] Step 1: Decomposing career gap...")
    decompose_prompt = DECOMPOSE_PROMPT.format(
        career_interest=career_interest,
        resume_text=resume_text
    )
    gap_analysis = await generate_text(decompose_prompt)

    # ── Step 2+3: Sequence and synthesize roadmap ──────────────────
    print("[CareerAdvisor] Step 2-3: Sequencing milestones and building roadmap...")
    roadmap_prompt = ROADMAP_PROMPT.format(
        career_interest=career_interest,
        gap_analysis=gap_analysis
    )
    roadmap_output = await generate_text(roadmap_prompt)

    # ── Parse JSON ─────────────────────────────────────────────────
    result = _parse_roadmap_result(roadmap_output)
    print(f"[CareerAdvisor] Complete. Timeline: {result.estimated_timeline}")
    return result


def _parse_roadmap_result(raw_output: str) -> CareerRoadmapResult:
    """
    Safely parse the LLM JSON output into a CareerRoadmapResult.
    """
    try:
        cleaned = re.sub(r"```(?:json)?", "", raw_output).strip()
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            data = json.loads(match.group())
            return CareerRoadmapResult(**data)
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        print(f"[CareerAdvisor] JSON parse warning: {e}. Using raw output.")

    # Fallback
    return CareerRoadmapResult(
        short_term_goals=["Build foundational skills in your target area"],
        mid_term_goals=["Complete relevant certifications"],
        long_term_goals=["Land your target role"],
        recommended_certifications=["Research certifications relevant to your field"],
        learning_path=["Start with online courses", "Build projects", "Network actively"],
        estimated_timeline="6-18 months depending on prior experience",
        planning_rationale=raw_output[:500]
    )
