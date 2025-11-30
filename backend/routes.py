from fastapi import APIRouter, HTTPException
from models import AnalyzeRequest, AnalyzeResponse, ExecuteRequest # Added ExecuteRequest
from service import analyze_code
from analysis_utils import execute_in_sandbox # Import the tool directly

analyze_router = APIRouter(prefix="/api", tags=["analyze"])

@analyze_router.post("/execute")
async def execute_code_endpoint(request: ExecuteRequest):
    """
    Executes code in the sandbox without AI analysis.
    """
    try:
        # Direct call to the existing utility
        result = execute_in_sandbox(request.language, request.code)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@analyze_router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_code_endpoint(request: AnalyzeRequest):
    """
    Analyze user's code using Socratic teaching method
    """
    try:
        result = await analyze_code(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))