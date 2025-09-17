"""
Pydantic schemas for the Intelligent Refactoring Assistant
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class AnalysisDepth(str, Enum):
    """Analysis depth levels"""
    SURFACE = "surface"
    MEDIUM = "medium"
    DEEP = "deep"


class RefactoringType(str, Enum):
    """Types of refactoring operations"""
    EXTRACT_METHOD = "extract_method"
    RENAME_VARIABLE = "rename_variable"
    REMOVE_DUPLICATION = "remove_duplication"
    SIMPLIFY_CONDITIONAL = "simplify_conditional"
    EXTRACT_CLASS = "extract_class"
    MOVE_METHOD = "move_method"
    INLINE_METHOD = "inline_method"
    REPLACE_MAGIC_NUMBER = "replace_magic_number"


class Priority(str, Enum):
    """Priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# Request Models
class RepositoryAnalysisRequest(BaseModel):
    """Request model for repository analysis"""
    repository_path: str = Field(..., description="Path to the repository")
    include_metrics: bool = Field(default=True, description="Include detailed metrics")
    analysis_depth: AnalysisDepth = Field(default=AnalysisDepth.MEDIUM, description="Depth of analysis")
    file_patterns: Optional[List[str]] = Field(default=None, description="File patterns to include")
    exclude_patterns: Optional[List[str]] = Field(default=None, description="File patterns to exclude")


class RefactoringRequest(BaseModel):
    """Request model for refactoring operations"""
    code_content: str = Field(..., description="Code content to refactor")
    file_path: str = Field(..., description="Path to the file")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")
    refactoring_type: Optional[RefactoringType] = Field(default=None, description="Specific refactoring type")
    refactoring_id: Optional[str] = Field(default=None, description="ID of refactoring to apply")
    auto_commit: bool = Field(default=False, description="Automatically commit changes")


# Response Models
class CodeIssue(BaseModel):
    """Model for code issues"""
    id: str
    type: str
    severity: Priority
    message: str
    file_path: str
    line_number: int
    column_number: Optional[int] = None
    suggestion: Optional[str] = None
    estimated_effort: Optional[str] = None  # e.g., "2 hours", "1 day"


class RefactoringSuggestion(BaseModel):
    """Model for refactoring suggestions"""
    id: str
    type: RefactoringType
    title: str
    description: str
    file_path: str
    line_start: int
    line_end: int
    original_code: str
    suggested_code: str
    explanation: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    estimated_impact: str
    estimated_effort: str
    priority: Priority


class TechnicalDebtItem(BaseModel):
    """Model for technical debt items"""
    id: str
    title: str
    description: str
    file_path: str
    debt_type: str  # e.g., "code_smell", "security", "performance"
    severity: Priority
    estimated_cost: float  # in hours
    business_impact: str
    suggested_solution: str


class CodeQualityMetrics(BaseModel):
    """Model for code quality metrics"""
    cyclomatic_complexity: float
    lines_of_code: int
    code_duplication_percentage: float
    test_coverage_percentage: Optional[float] = None
    maintainability_index: float
    technical_debt_ratio: float
    code_smells_count: int
    bugs_count: int
    vulnerabilities_count: int


class TechnicalDebtReport(BaseModel):
    """Model for technical debt report"""
    total_debt_hours: float
    total_debt_cost: float  # in currency
    debt_items: List[TechnicalDebtItem]
    debt_by_category: Dict[str, float]
    debt_trend: Optional[List[Dict[str, Any]]] = None
    recommendations: List[str]


class RepositoryAnalysisResponse(BaseModel):
    """Response model for repository analysis"""
    repository_path: str
    analysis_timestamp: datetime
    total_files_analyzed: int
    issues_found: List[CodeIssue]
    refactoring_suggestions: List[RefactoringSuggestion]
    code_quality_metrics: CodeQualityMetrics
    technical_debt_report: TechnicalDebtReport
    summary: str


class RefactoringResponse(BaseModel):
    """Response model for refactoring operations"""
    suggestions: List[RefactoringSuggestion]
    total_suggestions: int
    estimated_total_effort: str
    priority_breakdown: Dict[Priority, int]
    summary: str


class ApplyRefactoringResponse(BaseModel):
    """Response model for applying refactoring"""
    success: bool
    refactoring_id: str
    file_path: str
    changes_applied: str
    commit_hash: Optional[str] = None
    message: str


# Additional Models
class FileAnalysis(BaseModel):
    """Model for individual file analysis"""
    file_path: str
    language: str
    lines_of_code: int
    complexity_score: float
    issues: List[CodeIssue]
    suggestions: List[RefactoringSuggestion]


class RepositoryMetrics(BaseModel):
    """Model for repository-level metrics"""
    total_files: int
    total_lines_of_code: int
    languages_used: Dict[str, int]
    average_complexity: float
    hotspots: List[str]  # Files with most issues
    quality_gate_status: str  # "passed", "failed", "warning"


class LLMResponse(BaseModel):
    """Model for LLM service responses"""
    content: str
    model_used: str
    tokens_used: int
    confidence: float
    processing_time: float


class VectorSearchResult(BaseModel):
    """Model for vector search results"""
    content: str
    file_path: str
    similarity_score: float
    metadata: Dict[str, Any]
