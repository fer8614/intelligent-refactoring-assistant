import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Grid,
  Alert,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Divider,
  LinearProgress,
} from '@mui/material';
import {
  CloudUpload,
  Folder,
  Analytics,
  CheckCircle,
  Error,
  Warning,
  Info,
} from '@mui/icons-material';
import { apiService, RepositoryAnalysisRequest, RepositoryAnalysisResponse } from '../services/api';

const RepositoryAnalysis: React.FC = () => {
  const [repositoryPath, setRepositoryPath] = useState('');
  const [analysisDepth, setAnalysisDepth] = useState<'surface' | 'medium' | 'deep'>('medium');
  const [includeMetrics, setIncludeMetrics] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [analysisResult, setAnalysisResult] = useState<RepositoryAnalysisResponse | null>(null);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);

  const handleAnalyze = async () => {
    if (!repositoryPath.trim()) {
      setError('Please provide a repository path');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const request: RepositoryAnalysisRequest = {
        repository_path: repositoryPath,
        include_metrics: includeMetrics,
        analysis_depth: analysisDepth,
      };

      const result = await apiService.analyzeRepository(request);
      setAnalysisResult(result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to analyze repository');
      console.error('Analysis failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploadedFile(file);
    setLoading(true);
    setError(null);

    try {
      const result = await apiService.uploadRepository(file);
      // Handle upload result
      console.log('Upload result:', result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload repository');
      console.error('Upload failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical':
        return <Error color="error" />;
      case 'high':
        return <Warning color="warning" />;
      case 'medium':
        return <Info color="info" />;
      case 'low':
        return <CheckCircle color="success" />;
      default:
        return <Info />;
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'error';
      case 'high':
        return 'warning';
      case 'medium':
        return 'info';
      case 'low':
        return 'success';
      default:
        return 'default';
    }
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Repository Analysis
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Analyze your codebase for technical debt and refactoring opportunities
      </Typography>

      {/* Analysis Configuration */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Analysis Configuration
          </Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={8}>
              <TextField
                fullWidth
                label="Repository Path"
                value={repositoryPath}
                onChange={(e) => setRepositoryPath(e.target.value)}
                placeholder="/path/to/your/repository"
                helperText="Enter the local path to your repository"
                InputProps={{
                  startAdornment: <Folder sx={{ mr: 1, color: 'text.secondary' }} />,
                }}
              />
            </Grid>
            
            <Grid item xs={12} md={4}>
              <FormControl fullWidth>
                <InputLabel>Analysis Depth</InputLabel>
                <Select
                  value={analysisDepth}
                  label="Analysis Depth"
                  onChange={(e) => setAnalysisDepth(e.target.value as any)}
                >
                  <MenuItem value="surface">Surface - Quick scan</MenuItem>
                  <MenuItem value="medium">Medium - Balanced analysis</MenuItem>
                  <MenuItem value="deep">Deep - Comprehensive analysis</MenuItem>
                </Select>
              </FormControl>
            </Grid>
          </Grid>

          <Box sx={{ mt: 3, display: 'flex', gap: 2, alignItems: 'center' }}>
            <Button
              variant="contained"
              onClick={handleAnalyze}
              disabled={loading || !repositoryPath.trim()}
              startIcon={loading ? <CircularProgress size={20} /> : <Analytics />}
            >
              {loading ? 'Analyzing...' : 'Analyze Repository'}
            </Button>

            <Typography variant="body2" color="text.secondary">
              or
            </Typography>

            <Button
              variant="outlined"
              component="label"
              startIcon={<CloudUpload />}
              disabled={loading}
            >
              Upload Repository
              <input
                type="file"
                hidden
                accept=".zip,.tar,.tar.gz"
                onChange={handleFileUpload}
              />
            </Button>
          </Box>

          {uploadedFile && (
            <Alert severity="info" sx={{ mt: 2 }}>
              Uploaded: {uploadedFile.name} ({(uploadedFile.size / 1024 / 1024).toFixed(2)} MB)
            </Alert>
          )}
        </CardContent>
      </Card>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {loading && (
        <Card sx={{ mb: 3 }}>
          <CardContent>
            <Box display="flex" alignItems="center" mb={2}>
              <CircularProgress size={24} sx={{ mr: 2 }} />
              <Typography variant="h6">Analyzing Repository...</Typography>
            </Box>
            <LinearProgress />
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              This may take a few minutes depending on repository size and analysis depth.
            </Typography>
          </CardContent>
        </Card>
      )}

      {/* Analysis Results */}
      {analysisResult && (
        <Box>
          {/* Summary */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Analysis Summary
              </Typography>
              <Grid container spacing={3}>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="primary">
                      {analysisResult.total_files_analyzed}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Files Analyzed
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="error">
                      {analysisResult.issues_found.length}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Issues Found
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="info">
                      {analysisResult.refactoring_suggestions.length}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Suggestions
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="warning">
                      {analysisResult.code_quality_metrics.maintainability_index.toFixed(1)}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Maintainability Index
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
              
              <Divider sx={{ my: 2 }} />
              
              <Typography variant="body1">
                {analysisResult.summary}
              </Typography>
            </CardContent>
          </Card>

          {/* Code Quality Metrics */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Code Quality Metrics
              </Typography>
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Lines of Code
                    </Typography>
                    <Typography variant="h6">
                      {analysisResult.code_quality_metrics.lines_of_code.toLocaleString()}
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Cyclomatic Complexity
                    </Typography>
                    <Typography variant="h6">
                      {analysisResult.code_quality_metrics.cyclomatic_complexity.toFixed(1)}
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Technical Debt Ratio
                    </Typography>
                    <Typography variant="h6">
                      {(analysisResult.code_quality_metrics.technical_debt_ratio * 100).toFixed(1)}%
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Code Smells
                    </Typography>
                    <Typography variant="h6">
                      {analysisResult.code_quality_metrics.code_smells_count}
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>

          {/* Issues Found */}
          {analysisResult.issues_found.length > 0 && (
            <Card sx={{ mb: 3 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Issues Found ({analysisResult.issues_found.length})
                </Typography>
                {analysisResult.issues_found.slice(0, 10).map((issue) => (
                  <Box key={issue.id} sx={{ mb: 2, p: 2, border: 1, borderColor: 'divider', borderRadius: 1 }}>
                    <Box display="flex" alignItems="center" mb={1}>
                      {getSeverityIcon(issue.severity)}
                      <Chip
                        label={issue.severity}
                        color={getSeverityColor(issue.severity) as any}
                        size="small"
                        sx={{ ml: 1, mr: 2 }}
                      />
                      <Typography variant="subtitle2" sx={{ flexGrow: 1 }}>
                        {issue.message}
                      </Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary">
                      {issue.file_path}:{issue.line_number}
                    </Typography>
                    {issue.suggestion && (
                      <Typography variant="body2" sx={{ mt: 1, fontStyle: 'italic' }}>
                        Suggestion: {issue.suggestion}
                      </Typography>
                    )}
                  </Box>
                ))}
                {analysisResult.issues_found.length > 10 && (
                  <Typography variant="body2" color="text.secondary">
                    ... and {analysisResult.issues_found.length - 10} more issues
                  </Typography>
                )}
              </CardContent>
            </Card>
          )}

          {/* Technical Debt Report */}
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Technical Debt Report
              </Typography>
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Typography variant="body2" color="text.secondary">
                    Total Debt Hours
                  </Typography>
                  <Typography variant="h6">
                    {analysisResult.technical_debt_report.total_debt_hours.toFixed(1)} hours
                  </Typography>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Typography variant="body2" color="text.secondary">
                    Estimated Cost
                  </Typography>
                  <Typography variant="h6">
                    ${analysisResult.technical_debt_report.total_debt_cost.toLocaleString()}
                  </Typography>
                </Grid>
              </Grid>
              
              {analysisResult.technical_debt_report.recommendations.length > 0 && (
                <Box sx={{ mt: 2 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Recommendations:
                  </Typography>
                  <Box component="ul" sx={{ pl: 2 }}>
                    {analysisResult.technical_debt_report.recommendations.map((rec, index) => (
                      <Typography key={index} component="li" variant="body2" gutterBottom>
                        {rec}
                      </Typography>
                    ))}
                  </Box>
                </Box>
              )}
            </CardContent>
          </Card>
        </Box>
      )}
    </Box>
  );
};

export default RepositoryAnalysis;
