"""
════════════════════════════════════════════════════════════════════
  AGENT 3: Job Match Agent
  Design Pattern: TOOL USE PATTERN
════════════════════════════════════════════════════════════════════

The Tool Use Pattern equips an LLM agent with callable "tools"
(Python functions) that extend its capabilities beyond pure text
generation. The agent decides WHICH tools to call, WHEN, and HOW
to interpret their results.

Tools available to this agent:
  - search_job_roles(career_interest, skills)
      → Returns a curated list of relevant job roles with requirements
  - calculate_match_score(candidate_skills, job_requirements)
      → Computes a percentage match between candidate and role

Agent workflow:
  1. Extract candidate skills from resume (LLM)
  2. Call tool: search_job_roles → get candidate roles
  3. Call tool: calculate_match_score for each role
  4. LLM synthesizes results into ranked recommendations

Flow:
  resume_text + career_interest
           │
           ▼
  [LLM: Extract Skills]
           │
           ▼
  [Tool: search_job_roles()]
           │
           ▼
  [Tool: calculate_match_score() × N roles]
           │
           ▼
  [LLM: Synthesize & Rank]
           │
           ▼
  JobMatchResult (structured)
"""

import json
import re
from backend.utils.llm_client import generate_text
from backend.models.schemas import JobMatchResult, JobMatch


# ──────────────────────────────────────────────
#  TOOL DEFINITIONS
# ──────────────────────────────────────────────

# Curated job role database — maps career domains to role templates
JOB_ROLE_DATABASE = {
    "software": [
        {"title": "Full Stack Developer", "required_skills": ["JavaScript", "React", "Node.js", "Python", "SQL", "REST APIs", "Git"]},
        {"title": "Backend Engineer", "required_skills": ["Python", "FastAPI", "Django", "SQL", "PostgreSQL", "Docker", "Redis"]},
        {"title": "Frontend Developer", "required_skills": ["JavaScript", "React", "TypeScript", "CSS", "HTML", "Webpack", "Testing"]},
        {"title": "DevOps Engineer", "required_skills": ["Docker", "Kubernetes", "CI/CD", "AWS", "Linux", "Terraform", "Python"]},
        {"title": "Data Engineer", "required_skills": ["Python", "SQL", "Spark", "Airflow", "ETL", "Data Warehousing", "Cloud"]},
    ],
    "data": [
        {"title": "Data Scientist", "required_skills": ["Python", "Machine Learning", "Statistics", "SQL", "TensorFlow", "Pandas", "NumPy"]},
        {"title": "ML Engineer", "required_skills": ["Python", "TensorFlow", "PyTorch", "MLOps", "Docker", "Cloud", "APIs"]},
        {"title": "Data Analyst", "required_skills": ["SQL", "Python", "Excel", "Tableau", "Power BI", "Statistics", "Communication"]},
        {"title": "AI Researcher", "required_skills": ["Python", "Deep Learning", "NLP", "Computer Vision", "Research", "Mathematics"]},
        {"title": "Business Intelligence Developer", "required_skills": ["SQL", "Power BI", "Tableau", "ETL", "Excel", "DAX"]},
    ],
    "ai": [
        {"title": "AI/ML Engineer", "required_skills": ["Python", "TensorFlow", "PyTorch", "LLMs", "Prompt Engineering", "APIs", "Docker"]},
        {"title": "NLP Engineer", "required_skills": ["Python", "NLP", "Transformers", "BERT", "spaCy", "Hugging Face", "SQL"]},
        {"title": "Computer Vision Engineer", "required_skills": ["Python", "OpenCV", "TensorFlow", "PyTorch", "CNNs", "CUDA"]},
        {"title": "LLM Application Developer", "required_skills": ["Python", "LangChain", "OpenAI API", "FastAPI", "Prompt Engineering", "Vector DBs"]},
        {"title": "MLOps Engineer", "required_skills": ["Python", "MLflow", "Docker", "Kubernetes", "CI/CD", "Cloud", "Monitoring"]},
    ],
    "cybersecurity": [
        {"title": "Security Analyst", "required_skills": ["Network Security", "SIEM", "Incident Response", "Python", "Linux", "Firewalls"]},
        {"title": "Penetration Tester", "required_skills": ["Kali Linux", "Metasploit", "Python", "Networking", "Web Security", "OWASP"]},
        {"title": "Cloud Security Engineer", "required_skills": ["AWS", "Azure", "IAM", "Security", "Compliance", "DevSecOps", "Python"]},
    ],
    "product": [
        {"title": "Product Manager", "required_skills": ["Product Strategy", "Agile", "User Research", "Data Analysis", "Communication", "Roadmapping"]},
        {"title": "UX Designer", "required_skills": ["Figma", "User Research", "Wireframing", "Prototyping", "CSS", "Usability Testing"]},
        {"title": "Business Analyst", "required_skills": ["Requirements Gathering", "SQL", "Excel", "Communication", "Process Mapping", "Agile"]},
    ],
    "default": [
        {"title": "Software Developer", "required_skills": ["Programming", "Problem Solving", "Git", "Communication", "Teamwork"]},
        {"title": "Project Manager", "required_skills": ["Project Management", "Agile", "Communication", "Leadership", "Risk Management"]},
        {"title": "Technical Writer", "required_skills": ["Writing", "Documentation", "Technical Knowledge", "Communication", "Tools"]},
        {"title": "Systems Administrator", "required_skills": ["Linux", "Windows", "Networking", "Cloud", "Scripting", "Security"]},
        {"title": "Solutions Architect", "required_skills": ["Cloud", "Architecture", "Communication", "Design Patterns", "Multiple Technologies"]},
    ]
}


def tool_search_job_roles(career_interest: str, candidate_skills: list[str]) -> list[dict]:
    """
    TOOL: Search and return relevant job roles based on career interest.
    
    This tool simulates a job market database lookup.
    Returns the top matching role templates for the career domain.
    """
    interest_lower = career_interest.lower()

    # Match career interest to a domain
    if any(k in interest_lower for k in ["software", "developer", "engineer", "web", "backend", "frontend"]):
        roles = JOB_ROLE_DATABASE["software"]
    elif any(k in interest_lower for k in ["data science", "data analyst", "analytics", "business intelligence"]):
        roles = JOB_ROLE_DATABASE["data"]
    elif any(k in interest_lower for k in ["ai", "artificial intelligence", "machine learning", "ml", "deep learning", "nlp"]):
        roles = JOB_ROLE_DATABASE["ai"]
    elif any(k in interest_lower for k in ["security", "cyber", "penetration", "hacking"]):
        roles = JOB_ROLE_DATABASE["cybersecurity"]
    elif any(k in interest_lower for k in ["product", "ux", "design", "business analyst"]):
        roles = JOB_ROLE_DATABASE["product"]
    else:
        roles = JOB_ROLE_DATABASE["default"]

    return roles


def tool_calculate_match_score(candidate_skills: list[str], job_requirements: list[str]) -> dict:
    """
    TOOL: Calculate match percentage between candidate skills and job requirements.
    
    Algorithm:
    - Fuzzy matching: a skill counts as matched if it appears (case-insensitive)
      as a substring of any candidate skill or vice versa
    - Returns matching skills, missing skills, and percentage
    """
    candidate_lower = [s.lower() for s in candidate_skills]
    matching = []
    missing = []

    for req in job_requirements:
        req_lower = req.lower()
        # Check if any candidate skill partially matches this requirement
        matched = any(
            req_lower in c or c in req_lower
            for c in candidate_lower
        )
        if matched:
            matching.append(req)
        else:
            missing.append(req)

    total = len(job_requirements)
    match_pct = int((len(matching) / total) * 100) if total > 0 else 0

    return {
        "match_percentage": match_pct,
        "matching_skills": matching,
        "missing_skills": missing
    }


# ──────────────────────────────────────────────
#  LLM PROMPTS
# ──────────────────────────────────────────────

SKILL_EXTRACTION_PROMPT = """
Extract all technical and professional skills from this resume as a JSON list.
Include programming languages, frameworks, tools, methodologies, and soft skills.

RESUME:
{resume_text}

Output ONLY a JSON array of skill strings. Example:
["Python", "React", "Machine Learning", "Project Management", "SQL"]

Return ONLY the JSON array, nothing else.
"""

SYNTHESIS_PROMPT = """
You are a career placement specialist. Based on the job match analysis below, 
provide a concise, encouraging recommendation summary.

Career Interest: {career_interest}
Candidate Skills: {candidate_skills}

Top Job Matches Found:
{matches_summary}

Write a 3-4 sentence summary that:
1. Highlights the best-fit role and why
2. Notes the candidate's key competitive advantages  
3. Briefly mentions the most critical skill to acquire
4. Ends with an encouraging, actionable next step

Keep it professional, specific, and motivating.
"""


# ──────────────────────────────────────────────
#  AGENT ENTRY POINT
# ──────────────────────────────────────────────

async def run_job_matcher(resume_text: str, career_interest: str) -> JobMatchResult:
    """
    Runs the Job Match Agent using the Tool Use Pattern.
    
    The agent:
    1. Uses LLM to extract candidate skills
    2. Calls tool_search_job_roles() to get relevant roles
    3. Calls tool_calculate_match_score() for each role
    4. Uses LLM to synthesize final recommendations
    
    Args:
        resume_text: Raw resume text
        career_interest: Target career domain
    
    Returns:
        JobMatchResult with ranked job matches and recommendation
    """
    tools_used = []

    # ── LLM: Extract candidate skills ─────────────────────────────
    print("[JobMatcher] Extracting candidate skills from resume...")
    skill_prompt = SKILL_EXTRACTION_PROMPT.format(resume_text=resume_text)
    skills_raw = await generate_text(skill_prompt)
    candidate_skills = _parse_skills_list(skills_raw)
    print(f"[JobMatcher] Extracted {len(candidate_skills)} skills")

    # ── Tool 1: Search job roles ───────────────────────────────────
    print("[JobMatcher] Calling tool: search_job_roles...")
    tools_used.append("search_job_roles(career_interest, candidate_skills)")
    job_roles = tool_search_job_roles(career_interest, candidate_skills)

    # ── Tool 2: Calculate match scores ────────────────────────────
    print("[JobMatcher] Calling tool: calculate_match_score for each role...")
    tools_used.append("calculate_match_score(candidate_skills, job_requirements)")

    job_matches = []
    for role in job_roles:
        match_data = tool_calculate_match_score(candidate_skills, role["required_skills"])
        job_matches.append(JobMatch(
            title=role["title"],
            match_percentage=match_data["match_percentage"],
            required_skills=role["required_skills"],
            matching_skills=match_data["matching_skills"],
            missing_skills=match_data["missing_skills"],
            description=f"Role requiring {len(role['required_skills'])} core competencies"
        ))

    # Sort by match percentage descending
    job_matches.sort(key=lambda x: x.match_percentage, reverse=True)
    top_matches = job_matches[:5]

    # ── LLM: Synthesize recommendation ────────────────────────────
    print("[JobMatcher] Synthesizing final recommendation...")
    matches_summary = "\n".join([
        f"- {m.title}: {m.match_percentage}% match (matching: {', '.join(m.matching_skills[:3])})"
        for m in top_matches
    ])

    synthesis_prompt = SYNTHESIS_PROMPT.format(
        career_interest=career_interest,
        candidate_skills=", ".join(candidate_skills[:10]),
        matches_summary=matches_summary
    )
    recommendation_summary = await generate_text(synthesis_prompt)

    best_fit = top_matches[0].title if top_matches else "General Professional Role"

    print(f"[JobMatcher] Complete. Best fit: {best_fit}")
    return JobMatchResult(
        top_matches=top_matches,
        best_fit_role=best_fit,
        tools_used=tools_used,
        recommendation_summary=recommendation_summary
    )


def _parse_skills_list(raw: str) -> list[str]:
    """Parse LLM output into a list of skill strings."""
    try:
        cleaned = re.sub(r"```(?:json)?", "", raw).strip()
        match = re.search(r"\[.*\]", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group())
    except (json.JSONDecodeError, ValueError):
        pass
    # Fallback: split by commas or newlines
    lines = re.split(r"[,\n]", raw)
    return [l.strip().strip('"\'[]') for l in lines if l.strip() and len(l.strip()) < 50][:20]
