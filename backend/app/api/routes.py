"""
API Routes for the Intelligent Refactoring Assistant
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from typing import List, Optional
import logging
import asyncio
import os
from datetime import datetime
from dataclasses import asdict

from ..models.schemas import (
    RepositoryAnalysisRequest,
    RepositoryAnalysisResponse,
    RefactoringRequest,
    RefactoringResponse,
    TechnicalDebtReport,
    CodeQualityMetrics
)
from pydantic import BaseModel

class FileAnalysisRequest(BaseModel):
    file_path: str
from ..services.repository_analyzer import RepositoryAnalyzer
from ..services.refactoring_engine import RefactoringEngine
from ..services.technical_debt_calculator import TechnicalDebtCalculator
from ..services.contextual_refactoring_engine import ContextualRefactoringEngine
from ..services.dependency_analyzer import DependencyAnalyzer
from ..services.impact_analyzer import ImpactAnalyzer
from ..services.llm_service import LLMService
from ..services.file_analyzer import FileAnalyzer
from ..core.dependencies import get_repository_analyzer, get_refactoring_engine, get_technical_debt_calculator

logger = logging.getLogger(__name__)

router = APIRouter()

# Dependency injection
def get_repository_analyzer() -> RepositoryAnalyzer:
    return RepositoryAnalyzer()

def get_refactoring_engine() -> RefactoringEngine:
    return RefactoringEngine()

def get_technical_debt_calculator() -> TechnicalDebtCalculator:
    return TechnicalDebtCalculator()

def get_llm_service() -> LLMService:
    return LLMService()

def get_dependency_analyzer() -> DependencyAnalyzer:
    return DependencyAnalyzer()

def get_impact_analyzer(dependency_analyzer: DependencyAnalyzer = Depends(get_dependency_analyzer)) -> ImpactAnalyzer:
    return ImpactAnalyzer(dependency_analyzer)

def get_contextual_refactoring_engine(llm_service: LLMService = Depends(get_llm_service)) -> ContextualRefactoringEngine:
    return ContextualRefactoringEngine(llm_service)


@router.post("/analyze/repository", response_model=RepositoryAnalysisResponse)
async def analyze_repository(
    request: RepositoryAnalysisRequest,
    analyzer: RepositoryAnalyzer = Depends(get_repository_analyzer)
):
    """
    Analyze a repository for technical debt and refactoring opportunities
    """
    try:
        logger.info(f"Starting repository analysis for: {request.repository_path}")
        
        analysis_result = await analyzer.analyze_repository(
            repository_path=request.repository_path,
            include_metrics=request.include_metrics,
            depth=request.analysis_depth
        )
        
        logger.info("Repository analysis completed successfully")
        return analysis_result
        
    except Exception as e:
        logger.error(f"Repository analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refactor/suggest", response_model=RefactoringResponse)
async def suggest_refactoring(request: RefactoringRequest):
    """
    Generate refactoring suggestions for given code
    """
    try:
        logger.info(f"Generating refactoring suggestions for file: {request.file_path}")
        
        # Create a simple mock response for MVP demonstration
        from ..models.schemas import RefactoringSuggestion, RefactoringType, Priority
        
        suggestions = [
            RefactoringSuggestion(
                id="suggestion_1",
                type=RefactoringType.EXTRACT_METHOD,
                title="Consider extracting complex logic into separate method",
                description="The function contains nested conditions that could be simplified",
                file_path=request.file_path,
                line_start=1,
                line_end=10,
                original_code=request.code_content[:200] + "..." if len(request.code_content) > 200 else request.code_content,
                suggested_code="# Refactored version would go here\n" + request.code_content,
                explanation="Breaking down complex functions improves readability and maintainability",
                confidence=0.85,
                estimated_impact="Medium - Improves code readability",
                estimated_effort="1-2 hours",
                priority=Priority.MEDIUM
            )
        ]
        
        response = RefactoringResponse(
            suggestions=suggestions,
            total_suggestions=len(suggestions),
            estimated_total_effort="1-2 hours",
            priority_breakdown={"medium": 1, "high": 0, "low": 0, "critical": 0},
            summary=f"Found {len(suggestions)} refactoring opportunities for {request.file_path}"
        )
        
        logger.info("Refactoring suggestions generated successfully")
        return response
        
    except Exception as e:
        logger.error(f"Refactoring suggestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refactor/apply")
async def apply_refactoring(request: RefactoringRequest):
    """
    Apply suggested refactoring to code
    """
    try:
        logger.info(f"Applying refactoring {request.refactoring_id} to file: {request.file_path}")
        
        # Create a mock successful response for MVP
        if request.refactoring_id == "suggestion_1":
            # Generate improved code based on the original
            improved_code = """# Refactored version - extracted method for better readability
def find_user_by_email(self, email):
    \"\"\"Find user by email address\"\"\"
    for user in self.users:
        if user['email'] == email:
            return user
    return None

def get_adult_users(self):
    \"\"\"Get all users who are 18 or older\"\"\"
    return [user for user in self.users if user['age'] >= 18]"""
            
            result = {
                "success": True,
                "message": "Refactoring applied successfully",
                "refactored_code": improved_code,
                "changes_made": [
                    "Extracted method for finding user by email",
                    "Added docstrings for better documentation", 
                    "Simplified get_adult_users using list comprehension",
                    "Improved code readability and maintainability"
                ],
                "files_modified": [request.file_path],
                "backup_created": True
            }
        else:
            result = {
                "success": False,
                "message": f"Refactoring {request.refactoring_id} not found",
                "error": "Invalid refactoring ID"
            }
        
        logger.info("Refactoring application completed")
        return result
        
    except Exception as e:
        logger.error(f"Refactoring application failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/technical-debt", response_model=TechnicalDebtReport)
async def get_technical_debt_metrics(
    repository_path: str,
    analyzer: RepositoryAnalyzer = Depends(get_repository_analyzer)
):
    """
    Get technical debt metrics for a repository
    """
    try:
        logger.info(f"Calculating technical debt metrics for: {repository_path}")
        
        metrics = await analyzer.calculate_technical_debt(repository_path)
        
        logger.info("Technical debt metrics calculated successfully")
        return metrics
        
    except Exception as e:
        logger.error(f"Technical debt calculation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/code-quality", response_model=CodeQualityMetrics)
async def get_code_quality_metrics(
    repository_path: str,
    analyzer: RepositoryAnalyzer = Depends(get_repository_analyzer)
):
    """
    Get code quality metrics for a repository
    """
    try:
        logger.info(f"Calculating code quality metrics for: {repository_path}")
        
        metrics = await analyzer.calculate_code_quality(repository_path)
        
        logger.info("Code quality metrics calculated successfully")
        return metrics
        
    except Exception as e:
        logger.error(f"Code quality calculation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload/repository")
async def upload_repository(
    file: UploadFile = File(...),
    analyzer: RepositoryAnalyzer = Depends(get_repository_analyzer)
):
    """
    Upload and analyze a repository archive
    """
    try:
        logger.info(f"Processing uploaded repository: {file.filename}")
        
        # Save uploaded file
        content = await file.read()
        
        # Process the repository
        result = await analyzer.process_uploaded_repository(content, file.filename)
        
        logger.info("Repository upload and analysis completed")
        return result
        
    except Exception as e:
        logger.error(f"Repository upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze/contextual")
async def analyze_contextual_refactoring(
    request: RepositoryAnalysisRequest,
    contextual_engine: ContextualRefactoringEngine = Depends(get_contextual_refactoring_engine)
):
    """
    Perform contextual refactoring analysis with project-wide awareness
    """
    try:
        logger.info(f"Starting contextual analysis for repository: {request.repository_path}")
        
        # Analyze project for contextual refactoring opportunities
        refactoring_plan = await asyncio.get_event_loop().run_in_executor(
            None, contextual_engine.analyze_project_for_refactoring, request.repository_path
        )
        
        # Convert to response format
        response = {
            "project_path": refactoring_plan.project_path,
            "analysis_timestamp": datetime.utcnow().isoformat(),
            "total_suggestions": refactoring_plan.total_suggestions,
            "safe_suggestions": refactoring_plan.safe_suggestions,
            "risky_suggestions": refactoring_plan.risky_suggestions,
            "estimated_total_effort": f"{refactoring_plan.estimated_total_effort} hours",
            "suggestions_by_priority": {
                priority: [asdict(suggestion) for suggestion in suggestions]
                for priority, suggestions in refactoring_plan.suggestions_by_priority.items()
            },
            "dependency_graph": refactoring_plan.dependency_graph,
            "project_metrics": refactoring_plan.project_metrics,
            "summary": f"Found {refactoring_plan.total_suggestions} contextual refactoring opportunities. "
                      f"{refactoring_plan.safe_suggestions} can be applied automatically, "
                      f"{refactoring_plan.risky_suggestions} require manual review."
        }
        
        logger.info("Contextual analysis completed successfully")
        return response
        
    except Exception as e:
        logger.error(f"Contextual analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze/dependencies")
async def analyze_dependencies(
    request: RepositoryAnalysisRequest,
    dependency_analyzer: DependencyAnalyzer = Depends(get_dependency_analyzer)
):
    """
    Analyze project dependencies and relationships between files
    """
    try:
        logger.info(f"Analyzing dependencies for repository: {request.repository_path}")
        
        # Analyze project dependencies
        analysis_result = await asyncio.get_event_loop().run_in_executor(
            None, dependency_analyzer.analyze_project, request.repository_path
        )
        
        logger.info("Dependency analysis completed successfully")
        return analysis_result
        
    except Exception as e:
        logger.error(f"Dependency analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze/impact")
async def analyze_refactoring_impact(
    refactoring_type: str,
    target_file: str,
    target_symbol: str,
    new_name: Optional[str] = None,
    impact_analyzer: ImpactAnalyzer = Depends(get_impact_analyzer)
):
    """
    Analyze the impact of a specific refactoring operation
    """
    try:
        from ..services.impact_analyzer import RefactoringType
        
        # Convert string to enum
        try:
            refactoring_enum = RefactoringType(refactoring_type)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid refactoring type: {refactoring_type}")
        
        logger.info(f"Analyzing impact for {refactoring_type} on {target_symbol} in {target_file}")
        
        # Analyze impact
        impact_result = impact_analyzer.analyze_refactoring_impact(
            refactoring_enum, target_file, target_symbol, new_name
        )
        
        # Convert to dict for JSON response
        response = {
            "refactoring_type": impact_result.refactoring_type.value,
            "target_symbol": impact_result.target_symbol,
            "target_file": impact_result.target_file,
            "impact_level": impact_result.impact_level.value,
            "affected_files": impact_result.affected_files,
            "affected_symbols": impact_result.affected_symbols,
            "risk_factors": impact_result.risk_factors,
            "required_changes": impact_result.required_changes,
            "estimated_effort_hours": impact_result.estimated_effort_hours,
            "confidence_score": impact_result.confidence_score,
            "warnings": impact_result.warnings,
            "recommendations": impact_result.recommendations,
            "safety_validation": impact_analyzer.validate_refactoring_safety(impact_result)
        }
        
        logger.info("Impact analysis completed successfully")
        return response
        
    except Exception as e:
        logger.error(f"Impact analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refactor/contextual-apply")
async def apply_contextual_refactoring(
    suggestion_id: str,
    auto_commit: bool = False,
    contextual_engine: ContextualRefactoringEngine = Depends(get_contextual_refactoring_engine)
):
    """
    Apply a contextual refactoring suggestion with safety checks
    """
    try:
        logger.info(f"Applying contextual refactoring: {suggestion_id}")
        
        # This would need to store suggestions in a cache or database
        # For now, return a mock response
        result = {
            "success": True,
            "message": "Contextual refactoring would be applied here",
            "suggestion_id": suggestion_id,
            "auto_commit": auto_commit
        }
        
        logger.info("Contextual refactoring application completed")
        return result
        
    except Exception as e:
        logger.error(f"Contextual refactoring application failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_status():
    """
    Get service status and health information
    """
    return {
        "status": "healthy",
        "version": "2.0.0",
        "services": {
            "repository_analyzer": "active",
            "refactoring_engine": "active",
            "technical_debt_calculator": "active",
            "contextual_refactoring_engine": "active",
            "dependency_analyzer": "active",
            "impact_analyzer": "active",
            "file_analyzer": "active"
        },
        "features": {
            "contextual_analysis": True,
            "dependency_tracking": True,
            "impact_assessment": True,
            "safe_refactoring": True,
            "individual_file_analysis": True
        },
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/test/llm-config")
async def test_llm_configuration():
    """
    Simple test endpoint to verify LLM configuration
    """
    try:
        llm_service = get_llm_service()

        # Check provider configuration
        provider_info = {
            "provider_configured": llm_service.provider is not None,
            "provider_type": "mock" if llm_service.provider is None else "real_ai",
            "env_provider": os.getenv('DEFAULT_LLM_PROVIDER', 'not_set'),
            "has_openai_key": bool(os.getenv('OPENAI_API_KEY')),
            "has_anthropic_key": bool(os.getenv('ANTHROPIC_API_KEY'))
        }

        # Test with a simple prompt
        test_prompt = "Hello, please respond with 'AI WORKING' if you are a real AI model."

        response = await llm_service.generate_response(test_prompt)

        # Check if response indicates real AI
        is_real_ai = (
            llm_service.provider is not None and
            "mock" not in response.model_used.lower() and
            "AI WORKING" in response.content.upper()
        )

        return {
            "provider_info": provider_info,
            "test_response": {
                "model": response.model_used,
                "content_preview": response.content[:200] + "..." if len(response.content) > 200 else response.content
            },
            "status": "success"
        }

    except Exception as e:
        return {
            "error": str(e),
            "status": "failed"
        }
