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
  InsertDriveFile,
} from '@mui/icons-material';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { apiService } from '../services/api';

interface FileAnalysisResult {
  file_path: string;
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
  file_metrics: {
    total_lines: number;
    code_lines: number;
    file_size_bytes: number;
    complexity_score: number;
    maintainability_index: number;
  };
  summary: string;
}

const IndividualFileAnalysis: React.FC = () => {
  const [filePath, setFilePath] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [analysisResult, setAnalysisResult] = useState<FileAnalysisResult | null>(null);
  const [applyingRefactoring, setApplyingRefactoring] = useState<string | null>(null);

  const handleAnalyzeFile = async () => {
    if (!filePath.trim()) {
      setError('Please provide a file path');
      return;
    }

    setLoading(true);
    setError(null);
    setAnalysisResult(null);

    console.log('🔍 Starting individual file analysis for:', filePath);

    try {
      const response = await fetch('http://localhost:8000/api/v1/analyze/file', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          file_path: filePath.trim()
        }),
      });

      if (!response.ok) {
        const errorText = await response.text();
        const errorMessage = errorText || 'Failed to analyze file';
        throw errorMessage;
      }

      const result = await response.json();
      setAnalysisResult(result);
      
      console.log('✅ Individual file analysis completed:', result);
      
      if (result.total_suggestions === 0) {
        setError('No refactoring opportunities found in this file. The code quality looks good!');
      }
    } catch (err: unknown) {
      console.error('❌ Individual file analysis failed:', err);
      const errorMessage = (err && typeof err === 'object' && 'message' in err)
        ? String(err.message)
        : 'Failed to analyze file';
      setError(errorMessage);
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
      console.log('🔧 Applying refactoring:', suggestion.id);
      
      // This would call the apply refactoring endpoint
      // For now, we'll just show a success message
      setTimeout(() => {
        console.log('✅ Refactoring applied successfully (simulated)');
        setApplyingRefactoring(null);
        // Refresh analysis to show updated results
        handleAnalyzeFile();
      }, 2000);
      
    } catch (err: any) {
      console.error('❌ Apply refactoring failed:', err);
      setError(err.message || 'Failed to apply refactoring');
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
    <Accordion key={`file-suggestion-${index}-${suggestion.id || Math.random()}`} sx={{ mb: 2 }}>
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
        Individual File Analysis
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Analyze a single file for refactoring opportunities with AI-powered suggestions
      </Typography>

      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            File Analysis
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={8}>
              <TextField
                fullWidth
                label="File Path"
                placeholder="/path/to/your/file.py"
                value={filePath}
                onChange={(e) => setFilePath(e.target.value)}
                helperText="Enter the full path to the file you want to analyze"
                disabled={loading}
                InputProps={{
                  startAdornment: <InsertDriveFile sx={{ mr: 1, color: 'text.secondary' }} />,
                }}
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <Button
                variant="contained"
                onClick={handleAnalyzeFile}
                disabled={loading}
                startIcon={loading ? <CircularProgress size={20} /> : <Code />}
                size="large"
                fullWidth
                sx={{ height: '56px' }}
              >
                {loading ? 'Analyzing File...' : 'Analyze File'}
              </Button>
            </Grid>
          </Grid>

          {loading && (
            <Box mt={2}>
              <LinearProgress />
              <Typography variant="body2" color="text.secondary" mt={1}>
                Analyzing file for refactoring opportunities...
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
                Analysis Results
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
                      {analysisResult.file_metrics.complexity_score.toFixed(1)}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Complexity Score
                    </Typography>
                  </Paper>
                </Grid>
              </Grid>
              
              {/* File Metrics */}
              <Box mt={3}>
                <Typography variant="h6" gutterBottom>
                  File Metrics
                </Typography>
                <Grid container spacing={2}>
                  <Grid item xs={6} md={3}>
                    <Box textAlign="center">
                      <Typography variant="h6">{analysisResult.file_metrics.total_lines}</Typography>
                      <Typography variant="body2" color="text.secondary">Total Lines</Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6} md={3}>
                    <Box textAlign="center">
                      <Typography variant="h6">{analysisResult.file_metrics.code_lines}</Typography>
                      <Typography variant="body2" color="text.secondary">Code Lines</Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6} md={3}>
                    <Box textAlign="center">
                      <Typography variant="h6">{(analysisResult.file_metrics.file_size_bytes / 1024).toFixed(1)}KB</Typography>
                      <Typography variant="body2" color="text.secondary">File Size</Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6} md={3}>
                    <Box textAlign="center">
                      <Typography variant="h6">{analysisResult.file_metrics.maintainability_index.toFixed(1)}</Typography>
                      <Typography variant="body2" color="text.secondary">Maintainability</Typography>
                    </Box>
                  </Grid>
                </Grid>
              </Box>
              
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

export default IndividualFileAnalysis;
