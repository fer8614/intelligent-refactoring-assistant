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
  Chip,
  Divider,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Paper,
  LinearProgress,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  ExpandMore,
  Code,
  CheckCircle,
  Error,
  Warning,
  Info,
  PlayArrow,
  Folder,
  Security,
  Speed,
  ContentCopy,
} from '@mui/icons-material';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { apiService, ContextualRefactoringRequest, ContextualRefactoringResponse } from '../services/api';

const RefactoringSuggestions: React.FC = () => {
  const [repositoryPath, setRepositoryPath] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [analysisResult, setAnalysisResult] = useState<ContextualRefactoringResponse | null>(null);
  const [applyingRefactoring, setApplyingRefactoring] = useState<string | null>(null);

  const handleAnalyzeProject = async () => {
    if (!repositoryPath.trim()) {
      setError('Please provide a repository path');
      return;
    }

    setLoading(true);
    setError(null);
    setAnalysisResult(null);

    console.log('🔍 Starting contextual analysis for:', repositoryPath);

    try {
      const request: ContextualRefactoringRequest = {
        repository_path: repositoryPath.trim(),
      };

      const result = await apiService.getContextualRefactoringSuggestions(request);
      setAnalysisResult(result);
      
      console.log('✅ Contextual analysis completed:', result);
      
      if (result.total_suggestions === 0) {
        setError('No refactoring opportunities found in this project. The code quality looks good!');
      }
    } catch (err: any) {
      console.error('❌ Contextual analysis failed:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to analyze project');
    } finally {
      setLoading(false);
    }
  };

  const handleApplyRefactoring = async (suggestion: any) => {
    if (!suggestion.id) {
      setError('Invalid suggestion ID');
      return;
    }

    setApplyingRefactoring(suggestion.id);
    setError(null);

    try {
      console.log('🔧 Applying contextual refactoring:', suggestion.id);
      
      const result = await apiService.applyContextualRefactoring(suggestion.id, false);
      
      if (result.success) {
        console.log('✅ Refactoring applied successfully');
        // Refresh analysis to show updated results
        await handleAnalyzeProject();
      } else {
        setError(result.message || 'Failed to apply refactoring');
      }
    } catch (err: any) {
      console.error('❌ Apply refactoring failed:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to apply refactoring');
    } finally {
      setApplyingRefactoring(null);
    }
  };

  const getSeverityColor = (priority: string) => {
    switch (priority) {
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

  const getSeverityIcon = (priority: string) => {
    switch (priority) {
      case 'critical':
        return <Error color="error" />;
      case 'high':
        return <Warning color="warning" />;
      case 'medium':
        return <Info color="info" />;
      case 'low':
        return <CheckCircle color="success" />;
      default:
        return <Code />;
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  const renderSuggestion = (suggestion: any, index: number | string) => (
    <Accordion key={`suggestion-${index}-${suggestion.id || Math.random()}`} sx={{ mb: 2 }}>
      <AccordionSummary expandIcon={<ExpandMore />}>
        <Box display="flex" alignItems="center" width="100%">
          {getSeverityIcon(suggestion.priority)}
          <Box ml={2} flexGrow={1}>
            <Typography variant="h6" component="div">
              {suggestion.title}
            </Typography>
            <Box display="flex" alignItems="center" gap={1} mt={1}>
              <Chip
                label={suggestion.priority}
                color={getSeverityColor(suggestion.priority) as any}
                size="small"
              />
              <Chip
                label={`Confidence: ${Math.round(suggestion.confidence * 100)}%`}
                variant="outlined"
                size="small"
              />
              <Chip
                label={suggestion.estimated_effort}
                variant="outlined"
                size="small"
              />
              {suggestion.auto_applicable && (
                <Chip
                  label="Auto-applicable"
                  color="success"
                  size="small"
                  icon={<Security />}
                />
              )}
            </Box>
          </Box>
        </Box>
      </AccordionSummary>
      <AccordionDetails>
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Typography variant="body1" paragraph>
              {suggestion.description}
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              {suggestion.explanation}
            </Typography>
          </Grid>

          {suggestion.affected_files && suggestion.affected_files.length > 0 && (
            <Grid item xs={12}>
              <Typography variant="subtitle2" gutterBottom>
                Affected Files ({suggestion.affected_files.length}):
              </Typography>
              <Box display="flex" flexWrap="wrap" gap={1}>
                {suggestion.affected_files.map((file: string, idx: number) => (
                  <Chip
                    key={idx}
                    label={file.split('/').pop()}
                    variant="outlined"
                    size="small"
                    icon={<Folder />}
                  />
                ))}
              </Box>
            </Grid>
          )}

          {suggestion.impact_analysis && (
            <Grid item xs={12}>
              <Paper sx={{ p: 2, bgcolor: 'grey.50' }}>
                <Typography variant="subtitle2" gutterBottom>
                  Impact Analysis:
                </Typography>
                <Box display="flex" gap={2} mb={1}>
                  <Chip
                    label={`Impact: ${suggestion.impact_analysis.impact_level}`}
                    color={suggestion.impact_analysis.impact_level === 'safe' ? 'success' : 'warning'}
                    size="small"
                  />
                  <Chip
                    label={`Safety Score: ${Math.round(suggestion.safety_score * 100)}%`}
                    color={suggestion.safety_score > 0.8 ? 'success' : 'warning'}
                    size="small"
                  />
                </Box>
                {suggestion.impact_analysis.warnings && suggestion.impact_analysis.warnings.length > 0 && (
                  <Alert severity="warning" sx={{ mt: 1 }}>
                    <Typography variant="body2">
                      {suggestion.impact_analysis.warnings.join('; ')}
                    </Typography>
                  </Alert>
                )}
              </Paper>
            </Grid>
          )}

          <Grid item xs={12} md={6}>
            <Typography variant="subtitle2" gutterBottom>
              Original Code:
            </Typography>
            <Paper sx={{ position: 'relative' }}>
              <IconButton
                size="small"
                onClick={() => copyToClipboard(suggestion.original_code)}
                sx={{ position: 'absolute', top: 8, right: 8, zIndex: 1 }}
              >
                <ContentCopy fontSize="small" />
              </IconButton>
              <SyntaxHighlighter
                language="python"
                style={tomorrow}
                customStyle={{ margin: 0, fontSize: '0.875rem' }}
              >
                {suggestion.original_code}
              </SyntaxHighlighter>
            </Paper>
          </Grid>

          <Grid item xs={12} md={6}>
            <Typography variant="subtitle2" gutterBottom>
              Suggested Code:
            </Typography>
            <Paper sx={{ position: 'relative' }}>
              <IconButton
                size="small"
                onClick={() => copyToClipboard(suggestion.suggested_code)}
                sx={{ position: 'absolute', top: 8, right: 8, zIndex: 1 }}
              >
                <ContentCopy fontSize="small" />
              </IconButton>
              <SyntaxHighlighter
                language="python"
                style={tomorrow}
                customStyle={{ margin: 0, fontSize: '0.875rem' }}
              >
                {suggestion.suggested_code}
              </SyntaxHighlighter>
            </Paper>
          </Grid>

          <Grid item xs={12}>
            <Box display="flex" gap={2} justifyContent="flex-end">
              <Button
                variant="outlined"
                onClick={() => handleApplyRefactoring(suggestion)}
                disabled={applyingRefactoring === suggestion.id || !suggestion.auto_applicable}
                startIcon={
                  applyingRefactoring === suggestion.id ? (
                    <CircularProgress size={20} />
                  ) : (
                    <PlayArrow />
                  )
                }
              >
                {applyingRefactoring === suggestion.id
                  ? 'Applying...'
                  : suggestion.auto_applicable
                  ? 'Apply Refactoring'
                  : 'Manual Review Required'}
              </Button>
            </Box>
          </Grid>
        </Grid>
      </AccordionDetails>
    </Accordion>
  );

  const renderSuggestionsByPriority = () => {
    if (!analysisResult) return null;

    const priorities = ['critical', 'high', 'medium', 'low'];
    
    return priorities.map(priority => {
      const suggestions = analysisResult.suggestions_by_priority[priority as keyof typeof analysisResult.suggestions_by_priority];
      
      if (!suggestions || suggestions.length === 0) return null;

      return (
        <Box key={priority} mb={4}>
          <Typography variant="h5" gutterBottom sx={{ textTransform: 'capitalize' }}>
            {priority} Priority ({suggestions.length})
          </Typography>
            {suggestions.map((suggestion, index) => renderSuggestion(suggestion, `${priority}-${index}`))}
        </Box>
      );
    });
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Contextual Refactoring Suggestions
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Get AI-powered refactoring suggestions with project-wide context awareness
      </Typography>

      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Project Analysis
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={8}>
              <TextField
                fullWidth
                label="Repository Path"
                placeholder="/path/to/your/project"
                value={repositoryPath}
                onChange={(e) => setRepositoryPath(e.target.value)}
                helperText="Enter the full path to your project directory"
                disabled={loading}
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <Button
                variant="contained"
                onClick={handleAnalyzeProject}
                disabled={loading}
                startIcon={loading ? <CircularProgress size={20} /> : <Code />}
                size="large"
                fullWidth
                sx={{ height: '56px' }}
              >
                {loading ? 'Analyzing Project...' : 'Analyze Project'}
              </Button>
            </Grid>
          </Grid>

          {loading && (
            <Box mt={2}>
              <LinearProgress />
              <Typography variant="body2" color="text.secondary" mt={1}>
                Performing contextual analysis... This may take a few moments for large projects.
              </Typography>
            </Box>
          )}
        </CardContent>
      </Card>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {analysisResult && (
        <>
          <Card sx={{ mb: 4 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Analysis Summary
              </Typography>
              <Grid container spacing={3}>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="primary">
                      {analysisResult.total_suggestions}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Total Suggestions
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="success.main">
                      {analysisResult.safe_suggestions}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Safe to Apply
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="warning.main">
                      {analysisResult.risky_suggestions}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Require Review
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center' }}>
                    <Typography variant="h4" color="info.main">
                      {analysisResult.project_metrics.code_quality_score.toFixed(1)}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Quality Score
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
              
              <Alert severity="info" sx={{ mt: 2 }}>
                {analysisResult.summary}
              </Alert>
            </CardContent>
          </Card>

          {renderSuggestionsByPriority()}
        </>
      )}
    </Box>
  );
};

export default RefactoringSuggestions;
