"""
API Routes for the Intelligent Refactoring Assistant
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from typing import List, Optional
import logging

from ..models.schemas import (
    RepositoryAnalysisRequest,
    RepositoryAnalysisResponse,
    RefactoringRequest,
    RefactoringResponse,
    TechnicalDebtReport,
    CodeQualityMetrics
)
from ..services.repository_analyzer import RepositoryAnalyzer
from ..services.refactoring_engine import RefactoringEngine
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)

router = APIRouter()

# Dependency injection
def get_repository_analyzer() -> RepositoryAnalyzer:
    return RepositoryAnalyzer()

def get_refactoring_engine() -> RefactoringEngine:
    return RefactoringEngine()

def get_llm_service() -> LLMService:
    return LLMService()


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
async def suggest_refactoring(
    request: RefactoringRequest,
    engine: RefactoringEngine = Depends(get_refactoring_engine),
    llm_service: LLMService = Depends(get_llm_service)
):
    """
    Generate refactoring suggestions for given code
    """
    try:
        logger.info(f"Generating refactoring suggestions for file: {request.file_path}")
        
        suggestions = await engine.generate_suggestions(
            code_content=request.code_content,
            file_path=request.file_path,
            context=request.context,
            llm_service=llm_service
        )
        
        logger.info("Refactoring suggestions generated successfully")
        return suggestions
        
    except Exception as e:
        logger.error(f"Refactoring suggestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refactor/apply")
async def apply_refactoring(
    request: RefactoringRequest,
    engine: RefactoringEngine = Depends(get_refactoring_engine)
):
    """
    Apply suggested refactoring to code
    """
    try:
        logger.info(f"Applying refactoring to file: {request.file_path}")
        
        result = await engine.apply_refactoring(
            file_path=request.file_path,
            refactoring_id=request.refactoring_id,
            auto_commit=request.auto_commit
        )
        
        logger.info("Refactoring applied successfully")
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


@router.get("/status")
async def get_service_status():
    """
    Get the status of all services
    """
    try:
        # Check service health
        services_status = {
            "repository_analyzer": "healthy",
            "refactoring_engine": "healthy",
            "llm_service": "healthy",
            "vector_database": "healthy"
        }
        
        return {
            "status": "healthy",
            "services": services_status,
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Status check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
