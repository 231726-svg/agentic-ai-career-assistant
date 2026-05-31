# 🤖 Agentic AI Career & Resume Assistant

A production-ready multi-agent AI system that analyzes resumes and generates comprehensive career guidance using three specialist AI agents running concurrently.

---

## 🏗️ Architecture

```
career-assistant/
├── backend/
│   ├── main.py                    ← FastAPI app + /analyze endpoint
│   ├── orchestrator.py            ← Multi-agent coordinator
│   ├── agents/
│   │   ├── resume_analyzer.py     ← Agent 1: Reflection Pattern
│   │   ├── career_advisor.py      ← Agent 2: Planning Pattern
│   │   └── job_matcher.py         ← Agent 3: Tool Use Pattern
│   ├── models/
│   │   └── schemas.py             ← Pydantic request/response models
│   └── utils/
│       └── llm_client.py          ← Shared Gemini LLM client
├── frontend/
│   ├── index.html                 ← Main UI
│   ├── styles.css                 ← Dark glassmorphism design
│   └── app.js                     ← API calls + result rendering
├── n8n/
│   └── career_assistant_workflow.json ← n8n import-ready workflow
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🤖 Agent Design Patterns

### Agent 1: Resume Analyzer — **Reflection Pattern**
Uses a two-pass approach:
1. **Pass 1 (Generate):** Produce an initial resume analysis
2. **Pass 2 (Reflect):** Self-critique the analysis and produce a refined output

```
Resume Text → Initial Analysis → Self-Critique → Refined Output ✓
```

### Agent 2: Career Advisor — **Planning Pattern**
Decomposes a complex career goal into an ordered, actionable plan:
1. **Step 1:** Identify skill gaps and prerequisites
2. **Step 2:** Sequence milestones by dependency
3. **Step 3:** Synthesize a structured roadmap with timeline

```
Career Interest + Skills Gap → Goal Decomposition → Roadmap ✓
```

### Agent 3: Job Matcher — **Tool Use Pattern**
LLM agent that calls Python tools to extend its capabilities:
- **Tool 1:** `search_job_roles(career_interest)` → curated job role database
- **Tool 2:** `calculate_match_score(skills, requirements)` → match percentage

```
Resume → [Tool: search_job_roles] → [Tool: calculate_match_score] → Ranked Matches ✓
```

### Orchestrator
Runs all 3 agents **concurrently** using `asyncio.gather()` then synthesizes a unified final recommendation.

```
User Request → asyncio.gather(Agent1, Agent2, Agent3) → Synthesis → Response ✓
```

---

## ⚡ Quick Start

### Step 1: Get a Gemini API Key (Free)
1. Go to https://aistudio.google.com/app/apikey
2. Click **Create API Key**
3. Copy your key

### Step 2: Set Up Environment
```powershell
# Navigate to project directory
cd "C:\Users\LEGEND\Desktop\GenAi lab project 231726 MalikAhmedNazir"

# Copy environment template
copy .env.example .env

# Edit .env and paste your Gemini API key
notepad .env
```

### Step 3: Install Dependencies
```powershell
# Create virtual environment (recommended)
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Start the Backend
```powershell
# From the project root directory
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
🚀 Agentic AI Career Assistant starting up...
   - Agent 1: Resume Analyzer (Reflection Pattern) ✓
   - Agent 2: Career Advisor (Planning Pattern) ✓
   - Agent 3: Job Matcher (Tool Use Pattern) ✓
   - Orchestrator: Multi-Agent Coordinator ✓
   Ready at http://localhost:8000
```

### Step 5: Open the Frontend
Open `frontend/index.html` directly in your browser, OR use a simple server:
```powershell
# Option A: Open directly in browser (may have CORS issues with some browsers)
start frontend\index.html

# Option B: Serve with Python (recommended)
python -m http.server 3000 --directory frontend
# Then open: http://localhost:3000
```

---

## 🔌 API Reference

### `GET /health`
Returns server status and active agents.

**Response:**
```json
{
  "status": "healthy",
  "service": "Agentic AI Career Assistant",
  "agents": ["ResumeAnalyzer", "CareerAdvisor", "JobMatcher"]
}
```

### `POST /analyze`
Main analysis endpoint. Dispatches to all 3 agents concurrently.

**Request:**
```json
{
  "resume_text": "John Doe | john@email.com\n\nEXPERIENCE\n...",
  "career_interest": "AI/ML Engineer"
}
```

**Response:**
```json
{
  "resume_analysis": {
    "identified_skills": ["Python", "TensorFlow"],
    "missing_skills": ["Docker", "MLOps"],
    "weaknesses": [...],
    "strengths": [...],
    "improvement_suggestions": [...],
    "overall_score": 72,
    "reflection_notes": "..."
  },
  "career_roadmap": {
    "short_term_goals": [...],
    "mid_term_goals": [...],
    "long_term_goals": [...],
    "recommended_certifications": [...],
    "learning_path": [...],
    "estimated_timeline": "12-18 months",
    "planning_rationale": "..."
  },
  "job_matches": {
    "top_matches": [
      {
        "title": "ML Engineer",
        "match_percentage": 71,
        "required_skills": [...],
        "matching_skills": [...],
        "missing_skills": [...],
        "description": "..."
      }
    ],
    "best_fit_role": "ML Engineer",
    "tools_used": ["search_job_roles(...)", "calculate_match_score(...)"],
    "recommendation_summary": "..."
  },
  "final_recommendation": "...",
  "processing_time_seconds": 12.4,
  "status": "success"
}
```

### Swagger UI
Interactive API documentation available at: http://localhost:8000/docs

---

## 📋 n8n Workflow

The `n8n/career_assistant_workflow.json` file is a ready-to-import n8n workflow.

### To Import:
1. Open your n8n instance (local or n8n.cloud)
2. Click **Workflows → Import from File**
3. Select `n8n/career_assistant_workflow.json`
4. The workflow includes:
   - **Webhook Trigger** — receives POST with `{resume_text, career_interest}`
   - **Resume Analyzer** — Code node (Reflection Pattern)
   - **Career Advisor** — Code node (Planning Pattern)
   - **Job Match Agent** — Code node (Tool Use Pattern)
   - **Merge** — Combines all 3 agent outputs
   - **Orchestrator** — Synthesizes final recommendation
   - **Respond to Webhook** — Returns JSON response

> **Note:** The n8n workflow uses JavaScript Function nodes to simulate agent logic.
> For real AI, connect Google Gemini or OpenAI AI nodes before the Code nodes.

---

## 🧪 Test the API

```powershell
# Health check
curl http://localhost:8000/health

# Full analysis (PowerShell)
$body = @{
    resume_text = "Jane Smith | jane@email.com | GitHub: github.com/jane\n\nEXPERIENCE\nData Analyst, TechCorp (2022-Present)\n- Analyzed datasets using Python and SQL\n- Built Tableau dashboards for 50+ stakeholders\n- Applied ML models for churn prediction\n\nEDUCATION\nB.Sc. Statistics, University of ABC (2022)\n\nSKILLS\nPython, SQL, Pandas, NumPy, Scikit-learn, Tableau, Excel, R, Statistics"
    career_interest = "Data Scientist"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/analyze" -Method POST -Body $body -ContentType "application/json"
```

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend Framework | FastAPI + Uvicorn |
| LLM Provider | Google Gemini 1.5 Flash |
| Async Concurrency | `asyncio.gather()` |
| Data Validation | Pydantic v2 |
| Frontend | Vanilla HTML/CSS/JS |
| Design | Dark Glassmorphism |
| Workflow | n8n |
| Config | python-dotenv |

---

## 🔒 Security Notes

- Never commit your `.env` file (it's in `.gitignore`)
- The `.env.example` file is safe to commit (no real keys)
- CORS is set to `*` for local development — restrict in production

---

## 👤 Author

**Malik Ahmed Nazir** — GenAI Lab Project 231726  
Built with Multi-Agent AI Design Patterns: Reflection · Planning · Tool Use
