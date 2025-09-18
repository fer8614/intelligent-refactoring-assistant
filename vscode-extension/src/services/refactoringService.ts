import axios, { AxiosInstance } from 'axios';
import * as vscode from 'vscode';

export interface RefactoringRequest {
    code_content: string;
    file_path: string;
    refactoring_id?: string;
    auto_commit?: boolean;
    context?: string;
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
    priority: string;
}

export interface RefactoringResponse {
    suggestions: RefactoringSuggestion[];
    total_suggestions: number;
    estimated_total_effort: string;
    priority_breakdown: Record<string, number>;
    summary: string;
}

export interface TechnicalDebtReport {
    total_debt_hours: number;
    total_debt_cost: number;
    debt_items: any[];
    debt_by_category: Record<string, number>;
    debt_trend: any;
    recommendations: string[];
}

export interface RepositoryAnalysisResponse {
    repository_path: string;
    analysis_timestamp: string;
    total_files_analyzed: number;
    issues_found: any[];
    refactoring_suggestions: RefactoringSuggestion[];
    code_quality_metrics: any;
    technical_debt_report: TechnicalDebtReport;
    summary: string;
}

export class RefactoringService {
    private api: AxiosInstance;
    private baseUrl: string;

    constructor() {
        this.baseUrl = this.getBackendUrl();
        this.api = axios.create({
            baseURL: `${this.baseUrl}/api/v1`,
            timeout: 30000,
            headers: {
                'Content-Type': 'application/json'
            }
        });

        // Add request interceptor for logging
        this.api.interceptors.request.use(
            (config) => {
                console.log(`[RefactoringService] ${config.method?.toUpperCase()} ${config.url}`);
                return config;
            },
            (error) => {
                console.error('[RefactoringService] Request error:', error);
                return Promise.reject(error);
            }
        );

        // Add response interceptor for error handling
        this.api.interceptors.response.use(
            (response) => {
                console.log(`[RefactoringService] Response: ${response.status}`);
                return response;
            },
            (error) => {
                console.error('[RefactoringService] Response error:', error);
                if (error.code === 'ECONNREFUSED') {
                    vscode.window.showErrorMessage(
                        'Cannot connect to Intelligent Refactoring backend. Please ensure the service is running.',
                        'Open Settings'
                    ).then(selection => {
                        if (selection === 'Open Settings') {
                            vscode.commands.executeCommand('workbench.action.openSettings', 'intelligentRefactoring.backendUrl');
                        }
                    });
                }
                return Promise.reject(error);
            }
        );
    }

    private getBackendUrl(): string {
        const config = vscode.workspace.getConfiguration('intelligentRefactoring');
        return config.get('backendUrl') || 'http://localhost:8000';
    }

    async checkHealth(): Promise<boolean> {
        try {
            const response = await this.api.get('/health');
            return response.data.status === 'healthy';
        } catch (error) {
            console.error('Health check failed:', error);
            return false;
        }
    }

    async analyzeRepository(repositoryPath: string): Promise<RepositoryAnalysisResponse> {
        try {
            const response = await this.api.post('/analyze/repository', {
                repository_path: repositoryPath,
                include_metrics: true,
                analysis_depth: 'medium'
            });
            return response.data;
        } catch (error) {
            console.error('Repository analysis failed:', error);
            throw new Error(`Repository analysis failed: ${error}`);
        }
    }

    async getRefactoringSuggestions(filePath: string, code: string): Promise<RefactoringSuggestion[]> {
        try {
            const response = await this.api.post('/refactor/suggest', {
                file_path: filePath,
                code_content: code,
                language: this.getFileLanguage(filePath)
            });
            return response.data;
        } catch (error) {
            console.error('Refactoring suggestions failed:', error);
            throw new Error(`Failed to get refactoring suggestions: ${error}`);
        }
    }

    async applyRefactoring(request: RefactoringRequest): Promise<any> {
        try {
            const response = await this.api.post('/refactor/apply', request);
            return response.data;
        } catch (error) {
            console.error('Apply refactoring failed:', error);
            throw new Error(`Failed to apply refactoring: ${error}`);
        }
    }

    async getTechnicalDebtMetrics(repositoryPath: string): Promise<TechnicalDebtReport> {
        try {
            const response = await this.api.get('/metrics/technical-debt', {
                params: { repository_path: repositoryPath }
            });
            return response.data;
        } catch (error) {
            console.error('Technical debt metrics failed:', error);
            throw new Error(`Failed to get technical debt metrics: ${error}`);
        }
    }

    async getStatus(): Promise<any> {
        try {
            const response = await this.api.get('/status');
            return response.data;
        } catch (error) {
            console.error('Status check failed:', error);
            throw new Error(`Failed to get status: ${error}`);
        }
    }

    // Utility methods for VS Code integration
    
    getFileLanguage(filePath: string): string {
        const extension = filePath.split('.').pop()?.toLowerCase();
        const languageMap: Record<string, string> = {
            'py': 'python',
            'js': 'javascript',
            'ts': 'typescript',
            'jsx': 'javascript',
            'tsx': 'typescript',
            'java': 'java',
            'cpp': 'cpp',
            'c': 'c',
            'cs': 'csharp',
            'go': 'go',
            'rs': 'rust',
            'php': 'php',
            'rb': 'ruby'
        };
        return languageMap[extension || ''] || 'unknown';
    }

    isFileSupported(filePath: string): boolean {
        const config = vscode.workspace.getConfiguration('intelligentRefactoring');
        const maxFileSize = config.get('maxFileSize', 1048576); // 1MB default
        
        try {
            const stats = require('fs').statSync(filePath);
            if (stats.size > maxFileSize) {
                return false;
            }
        } catch (error) {
            return false;
        }

        const supportedExtensions = ['.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.cs', '.go', '.rs', '.php', '.rb'];
        return supportedExtensions.some(ext => filePath.endsWith(ext));
    }

    shouldExcludeFile(filePath: string): boolean {
        const config = vscode.workspace.getConfiguration('intelligentRefactoring');
        const excludePatterns = config.get('excludePatterns', []);
        
        return excludePatterns.some((pattern: string) => 
            filePath.includes(pattern)
        );
    }

    // New contextual refactoring methods

    async getContextualRefactoringSuggestions(projectPath: string): Promise<any> {
        try {
            const response = await this.api.post('/analyze/contextual', {
                repository_path: projectPath
            });
            return response.data;
        } catch (error) {
            console.error('Contextual refactoring analysis failed:', error);
            throw new Error(`Failed to get contextual refactoring suggestions: ${error}`);
        }
    }

    async analyzeDependencies(projectPath: string): Promise<any> {
        try {
            const response = await this.api.post('/analyze/dependencies', {
                repository_path: projectPath
            });
            return response.data;
        } catch (error) {
            console.error('Dependency analysis failed:', error);
            throw new Error(`Failed to analyze dependencies: ${error}`);
        }
    }

    async analyzeRefactoringImpact(
        refactoringType: string,
        targetFile: string,
        targetSymbol: string,
        newName?: string
    ): Promise<any> {
        try {
            const params = new URLSearchParams({
                refactoring_type: refactoringType,
                target_file: targetFile,
                target_symbol: targetSymbol
            });
            
            if (newName) {
                params.append('new_name', newName);
            }

            const response = await this.api.post(`/analyze/impact?${params.toString()}`);
            return response.data;
        } catch (error) {
            console.error('Impact analysis failed:', error);
            throw new Error(`Failed to analyze refactoring impact: ${error}`);
        }
    }

    async applyContextualRefactoring(suggestionId: string, autoCommit: boolean = false): Promise<any> {
        try {
            const params = new URLSearchParams({
                suggestion_id: suggestionId,
                auto_commit: autoCommit.toString()
            });

            const response = await this.api.post(`/refactor/contextual-apply?${params.toString()}`);
            return response.data;
        } catch (error) {
            console.error('Contextual refactoring application failed:', error);
            throw new Error(`Failed to apply contextual refactoring: ${error}`);
        }
    }
}
