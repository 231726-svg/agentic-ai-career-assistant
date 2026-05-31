"""
════════════════════════════════════════════════════════════════════
  FastAPI Application Entry Point
  Agentic AI Career & Resume Assistant
════════════════════════════════════════════════════════════════════
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn

from backend.models.schemas import AnalyzeRequest, AnalyzeResponse, ErrorResponse
from backend.orchestrator import orchestrate


# ──────────────────────────────────────────────
#  APPLICATION LIFESPAN
# ──────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    print("🚀 Agentic AI Career Assistant starting up...")
    print("   - Agent 1: Resume Analyzer (Reflection Pattern) ✓")
    print("   - Agent 2: Career Advisor (Planning Pattern) ✓")
    print("   - Agent 3: Job Matcher (Tool Use Pattern) ✓")
    print("   - Orchestrator: Multi-Agent Coordinator ✓")
    print("   Ready at http://localhost:8000")
    yield
    print("🛑 Shutting down...")


# ──────────────────────────────────────────────
#  FASTAPI APP CONFIGURATION
# ──────────────────────────────────────────────

app = FastAPI(
    title="Agentic AI Career & Resume Assistant",
    description=(
        "A multi-agent AI system with three specialist agents "
        "(Reflection, Planning, Tool Use patterns) orchestrated "
        "to provide comprehensive career and resume analysis."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow all origins for local development
# In production, restrict to your frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ──────────────────────────────────────────────
#  ENDPOINTS
# ──────────────────────────────────────────────

@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Agentic AI Career Assistant",
        "agents": [
            "ResumeAnalyzer (Reflection Pattern)",
            "CareerAdvisor (Planning Pattern)",
            "JobMatcher (Tool Use Pattern)"
        ]
    }


@app.post(
    "/analyze",
    response_model=AnalyzeResponse,
    tags=["Analysis"],
    summary="Analyze resume and career interests",
    description=(
        "Dispatches request to all 3 specialist agents concurrently "
        "and returns a synthesized career analysis with resume feedback, "
        "career roadmap, job matches, and final recommendation."
    )
)
async def analyze(request: AnalyzeRequest):
    """
    Main analysis endpoint.
    
    Accepts resume text and career interest,
    runs all 3 agents in parallel via the orchestrator,
    and returns comprehensive career analysis.
    """
    try:
        result = await orchestrate(request)
        return result
    except ValueError as e:
        # Configuration errors (e.g., missing API key)
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status="error",
            message=exc.detail,
            detail=f"HTTP {exc.status_code}"
        ).model_dump()
    )


# ──────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
