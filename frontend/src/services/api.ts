import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export interface RepositoryAnalysisRequest {
  repository_path: string;
  include_metrics?: boolean;
  analysis_depth?: 'surface' | 'medium' | 'deep';
  file_patterns?: string[];
  exclude_patterns?: string[];
}

export interface RefactoringRequest {
  code_content: string;
  file_path: string;
  refactoring_id?: string;
  auto_commit?: boolean;
}

export interface ContextualRefactoringRequest {
  repository_path: string;
}

export interface ContextualRefactoringResponse {
  project_path: string;
  analysis_timestamp: string;
  total_suggestions: number;
  safe_suggestions: number;
  risky_suggestions: number;
  estimated_total_effort: string;
  suggestions_by_priority: {
    critical: any[];
    high: any[];
    medium: any[];
    low: any[];
  };
  dependency_graph: any;
  project_metrics: {
    code_quality_score: number;
    technical_debt_hours: number;
    refactoring_coverage: number;
    safety_ratio: number;
  };
  summary: string;
}

export interface DependencyAnalysisRequest {
  repository_path: string;
}

export interface ImpactAnalysisRequest {
  refactoring_type: string;
  target_file: string;
  target_symbol: string;
  new_name?: string;
}

export interface CodeIssue {
  id: string;
  type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  message: string;
  file_path: string;
  line_number: number;
  column_number?: number;
  suggestion?: string;
  estimated_effort?: string;
}

export interface RefactoringSuggestion {
  id: string;
  type: string;
  title: string;
  description: string;
  file_path: string;
  line_start: number;
  line_end: number;
  original_code: string;
  suggested_code: string;
  explanation: string;
  confidence: number;
  estimated_impact: string;
  estimated_effort: string;
  priority: 'low' | 'medium' | 'high' | 'critical';
}

export interface TechnicalDebtItem {
  id: string;
  title: string;
  description: string;
  file_path: string;
  debt_type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  estimated_cost: number;
  business_impact: string;
  suggested_solution: string;
}

export interface CodeQualityMetrics {
  cyclomatic_complexity: number;
  lines_of_code: number;
  code_duplication_percentage: number;
  test_coverage_percentage?: number;
  maintainability_index: number;
  technical_debt_ratio: number;
  code_smells_count: number;
  bugs_count: number;
  vulnerabilities_count: number;
}

export interface TechnicalDebtReport {
  total_debt_hours: number;
  total_debt_cost: number;
  debt_items: TechnicalDebtItem[];
  debt_by_category: Record<string, number>;
  debt_trend?: Array<Record<string, any>>;
  recommendations: string[];
}

export interface RepositoryAnalysisResponse {
  repository_path: string;
  analysis_timestamp: string;
  total_files_analyzed: number;
  issues_found: CodeIssue[];
  refactoring_suggestions: RefactoringSuggestion[];
  code_quality_metrics: CodeQualityMetrics;
  technical_debt_report: TechnicalDebtReport;
  summary: string;
}

export interface RefactoringResponse {
  suggestions: RefactoringSuggestion[];
  total_suggestions: number;
  estimated_total_effort: string;
  priority_breakdown: Record<string, number>;
  summary: string;
}

// API Methods
export const apiService = {
  // Repository Analysis
  analyzeRepository: async (request: RepositoryAnalysisRequest): Promise<RepositoryAnalysisResponse> => {
    const response = await api.post('/analyze/repository', request);
    return response.data;
  },

  // Refactoring Suggestions
  getRefactoringSuggestions: async (request: RefactoringRequest): Promise<RefactoringResponse> => {
    const response = await api.post('/refactor/suggest', request);
    return response.data;
  },

  // Apply Refactoring
  applyRefactoring: async (request: RefactoringRequest): Promise<any> => {
    const response = await api.post('/refactor/apply', request);
    return response.data;
  },

  // Technical Debt Metrics
  getTechnicalDebtMetrics: async (repositoryPath: string): Promise<TechnicalDebtReport> => {
    const response = await api.get(`/metrics/technical-debt?repository_path=${encodeURIComponent(repositoryPath)}`);
    return response.data;
  },

  // Code Quality Metrics
  getCodeQualityMetrics: async (repositoryPath: string): Promise<CodeQualityMetrics> => {
    const response = await api.get(`/metrics/code-quality?repository_path=${encodeURIComponent(repositoryPath)}`);
    return response.data;
  },

  // Upload Repository
  uploadRepository: async (file: File): Promise<any> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload/repository', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Service Status
  getServiceStatus: async (): Promise<any> => {
    const response = await api.get('/status');
    return response.data;
  },

  // Health Check
  healthCheck: async (): Promise<any> => {
    const response = await api.get('/health');
    return response.data;
  },

  // Contextual Refactoring Analysis
  getContextualRefactoringSuggestions: async (request: ContextualRefactoringRequest): Promise<ContextualRefactoringResponse> => {
    const response = await api.post('/analyze/contextual', request);
    return response.data;
  },

  // Dependency Analysis
  analyzeDependencies: async (request: DependencyAnalysisRequest): Promise<any> => {
    const response = await api.post('/analyze/dependencies', request);
    return response.data;
  },

  // Impact Analysis
  analyzeRefactoringImpact: async (request: ImpactAnalysisRequest): Promise<any> => {
    const params = new URLSearchParams({
      refactoring_type: request.refactoring_type,
      target_file: request.target_file,
      target_symbol: request.target_symbol,
    });
    
    if (request.new_name) {
      params.append('new_name', request.new_name);
    }

    const response = await api.post(`/analyze/impact?${params.toString()}`);
    return response.data;
  },

  // Apply Contextual Refactoring
  applyContextualRefactoring: async (suggestionId: string, autoCommit: boolean = false): Promise<any> => {
    const params = new URLSearchParams({
      suggestion_id: suggestionId,
      auto_commit: autoCommit.toString(),
    });

    const response = await api.post(`/refactor/contextual-apply?${params.toString()}`);
    return response.data;
  },
};

export default api;
