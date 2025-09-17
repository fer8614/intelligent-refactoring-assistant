# API Documentation

## Intelligent Refactoring Assistant API

This document describes the REST API endpoints for the Intelligent Refactoring Assistant.

### Base URL

```
http://localhost:8000/api/v1
```

### Authentication

Currently, the API does not require authentication. In production, implement proper authentication mechanisms.

## Endpoints

### Health Check

#### GET `/health`

Check if the service is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "intelligent-refactoring-assistant"
}
```

### Service Status

#### GET `/status`

Get the status of all services.

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "repository_analyzer": "healthy",
    "refactoring_engine": "healthy",
    "llm_service": "healthy",
    "vector_database": "healthy"
  },
  "version": "1.0.0"
}
```

### Repository Analysis

#### POST `/analyze/repository`

Analyze a repository for technical debt and refactoring opportunities.

**Request Body:**
```json
{
  "repository_path": "/path/to/repository",
  "include_metrics": true,
  "analysis_depth": "medium",
  "file_patterns": ["*.py", "*.js"],
  "exclude_patterns": ["test_*", "*.min.js"]
}
```

**Parameters:**
- `repository_path` (string, required): Path to the repository
- `include_metrics` (boolean, optional): Include detailed metrics (default: true)
- `analysis_depth` (string, optional): Analysis depth - "surface", "medium", or "deep" (default: "medium")
- `file_patterns` (array, optional): File patterns to include
- `exclude_patterns` (array, optional): File patterns to exclude

**Response:**
```json
{
  "repository_path": "/path/to/repository",
  "analysis_timestamp": "2023-12-07T10:30:00Z",
  "total_files_analyzed": 150,
  "issues_found": [...],
  "refactoring_suggestions": [...],
  "code_quality_metrics": {...},
  "technical_debt_report": {...},
  "summary": "Analysis summary text"
}
```

### Refactoring Suggestions

#### POST `/refactor/suggest`

Generate refactoring suggestions for given code.

**Request Body:**
```json
{
  "code_content": "def long_function():\n    # ... code ...",
  "file_path": "example.py",
  "context": {
    "project_type": "web_application",
    "framework": "django"
  }
}
```

**Parameters:**
- `code_content` (string, required): Code content to analyze
- `file_path` (string, required): Path to the file
- `context` (object, optional): Additional context information

**Response:**
```json
{
  "suggestions": [
    {
      "id": "uuid",
      "type": "extract_method",
      "title": "Extract method to reduce complexity",
      "description": "Break down complex function",
      "file_path": "example.py",
      "line_start": 10,
      "line_end": 25,
      "original_code": "original code here",
      "suggested_code": "refactored code here",
      "explanation": "Why this improves the code",
      "confidence": 0.85,
      "estimated_impact": "High - Improves maintainability",
      "estimated_effort": "2 hours",
      "priority": "high"
    }
  ],
  "total_suggestions": 5,
  "estimated_total_effort": "8 hours",
  "priority_breakdown": {
    "critical": 0,
    "high": 2,
    "medium": 2,
    "low": 1
  },
  "summary": "Found 5 refactoring opportunities"
}
```

#### POST `/refactor/apply`

Apply a specific refactoring suggestion.

**Request Body:**
```json
{
  "code_content": "original code",
  "file_path": "example.py",
  "refactoring_id": "uuid",
  "auto_commit": false
}
```

**Response:**
```json
{
  "success": true,
  "refactoring_id": "uuid",
  "file_path": "example.py",
  "changes_applied": "Applied extract_method refactoring",
  "commit_hash": "abc123def456",
  "message": "Refactoring applied successfully"
}
```

### Technical Debt Metrics

#### GET `/metrics/technical-debt`

Get technical debt metrics for a repository.

**Query Parameters:**
- `repository_path` (string, required): Path to the repository

**Response:**
```json
{
  "total_debt_hours": 45.5,
  "total_debt_cost": 4550.0,
  "debt_items": [...],
  "debt_by_category": {
    "complexity": 20.5,
    "duplication": 15.0,
    "naming": 10.0
  },
  "recommendations": [
    "Address 3 critical issues immediately",
    "Plan to resolve 8 high-priority issues"
  ]
}
```

#### GET `/metrics/code-quality`

Get code quality metrics for a repository.

**Query Parameters:**
- `repository_path` (string, required): Path to the repository

**Response:**
```json
{
  "cyclomatic_complexity": 3.2,
  "lines_of_code": 15420,
  "code_duplication_percentage": 0.12,
  "test_coverage_percentage": 85.5,
  "maintainability_index": 78.5,
  "technical_debt_ratio": 0.15,
  "code_smells_count": 23,
  "bugs_count": 5,
  "vulnerabilities_count": 2
}
```

### File Upload

#### POST `/upload/repository`

Upload and analyze a repository archive.

**Request:**
- Content-Type: `multipart/form-data`
- Body: File upload (ZIP, TAR, TAR.GZ)

**Response:**
```json
{
  "message": "Repository uploaded and analyzed successfully",
  "analysis_id": "uuid",
  "files_processed": 150
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "repository_path"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

Currently, no rate limiting is implemented. In production, consider implementing rate limiting to prevent abuse.

## Data Models

### CodeIssue
```json
{
  "id": "string",
  "type": "string",
  "severity": "low|medium|high|critical",
  "message": "string",
  "file_path": "string",
  "line_number": 0,
  "column_number": 0,
  "suggestion": "string",
  "estimated_effort": "string"
}
```

### RefactoringSuggestion
```json
{
  "id": "string",
  "type": "extract_method|rename_variable|remove_duplication|...",
  "title": "string",
  "description": "string",
  "file_path": "string",
  "line_start": 0,
  "line_end": 0,
  "original_code": "string",
  "suggested_code": "string",
  "explanation": "string",
  "confidence": 0.0,
  "estimated_impact": "string",
  "estimated_effort": "string",
  "priority": "low|medium|high|critical"
}
```

### CodeQualityMetrics
```json
{
  "cyclomatic_complexity": 0.0,
  "lines_of_code": 0,
  "code_duplication_percentage": 0.0,
  "test_coverage_percentage": 0.0,
  "maintainability_index": 0.0,
  "technical_debt_ratio": 0.0,
  "code_smells_count": 0,
  "bugs_count": 0,
  "vulnerabilities_count": 0
}
```

## Examples

### Analyze a Python Project

```bash
curl -X POST "http://localhost:8000/api/v1/analyze/repository" \
  -H "Content-Type: application/json" \
  -d '{
    "repository_path": "/path/to/python/project",
    "analysis_depth": "deep",
    "file_patterns": ["*.py"]
  }'
```

### Get Refactoring Suggestions

```bash
curl -X POST "http://localhost:8000/api/v1/refactor/suggest" \
  -H "Content-Type: application/json" \
  -d '{
    "code_content": "def calculate_total(items):\n    total = 0\n    for item in items:\n        if item.price > 0:\n            if item.discount > 0:\n                total += item.price - (item.price * item.discount / 100)\n            else:\n                total += item.price\n    return total",
    "file_path": "calculator.py"
  }'
```
