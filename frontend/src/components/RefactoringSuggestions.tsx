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
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Divider,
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
  ContentCopy,
  PlayArrow,
} from '@mui/icons-material';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { apiService, RefactoringRequest, RefactoringResponse, RefactoringSuggestion } from '../services/api';

const RefactoringSuggestions: React.FC = () => {
  const [codeContent, setCodeContent] = useState('');
  const [filePath, setFilePath] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [suggestions, setSuggestions] = useState<RefactoringResponse | null>(null);
  const [applyingRefactoring, setApplyingRefactoring] = useState<string | null>(null);

  const handleAnalyzeCode = async () => {
    console.log('🔍 Starting code analysis...');
    console.log('Code content length:', codeContent.length);
    console.log('File path:', filePath);
    
    if (!codeContent.trim()) {
      console.log('❌ No code content provided');
      setError('Please provide code content to analyze');
      return;
    }

    setLoading(true);
    setError(null);
    setSuggestions(null);

    try {
      const request: RefactoringRequest = {
        code_content: codeContent,
        file_path: filePath || 'untitled.py',
      };

      console.log('📤 Sending request:', request);
      const result = await apiService.getRefactoringSuggestions(request);
      console.log('📥 Received result:', result);
      setSuggestions(result);
    } catch (err: any) {
      console.error('❌ Analysis failed:', err);
      setError(err.response?.data?.detail || 'Failed to analyze code');
    } finally {
      setLoading(false);
    }
  };

  const handleApplyRefactoring = async (suggestion: RefactoringSuggestion) => {
    setApplyingRefactoring(suggestion.id);

    try {
      const request: RefactoringRequest = {
        code_content: codeContent,
        file_path: filePath || 'untitled.py',
        refactoring_id: suggestion.id,
        auto_commit: false,
      };

      const result = await apiService.applyRefactoring(request);
      
      if (result.success) {
        // Update the code content with the refactored version
        setCodeContent(suggestion.suggested_code);
        // Show success message
        setError(null);
      } else {
        setError(result.message || 'Failed to apply refactoring');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to apply refactoring');
      console.error('Refactoring failed:', err);
    } finally {
      setApplyingRefactoring(null);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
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
        return <Info />;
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

  const getLanguageFromPath = (path: string): string => {
    const extension = path.split('.').pop()?.toLowerCase();
    const languageMap: { [key: string]: string } = {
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
      'rb': 'ruby',
    };
    return languageMap[extension || ''] || 'text';
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Refactoring Suggestions
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Get AI-powered refactoring suggestions for your code
      </Typography>

      {/* Code Input */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Code Analysis
          </Typography>
          
          <Grid container spacing={2} sx={{ mb: 2 }}>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="File Path (optional)"
                value={filePath}
                onChange={(e) => setFilePath(e.target.value)}
                placeholder="example.py"
                helperText="Helps determine the programming language"
              />
            </Grid>
          </Grid>

          <TextField
            fullWidth
            multiline
            rows={12}
            label="Code Content"
            value={codeContent}
            onChange={(e) => setCodeContent(e.target.value)}
            placeholder="Paste your code here..."
            sx={{ mb: 2, fontFamily: 'monospace' }}
          />

          <Box sx={{ display: 'flex', gap: 2 }}>
            <Button
              variant="contained"
              onClick={handleAnalyzeCode}
              disabled={loading}
              startIcon={loading ? <CircularProgress size={20} /> : <Code />}
              size="large"
              sx={{ minWidth: 200 }}
            >
              {loading ? 'Analyzing...' : 'Analyze Code'}
            </Button>
            
            <Button
              variant="outlined"
              onClick={() => {
                console.log('🧪 Test button clicked');
                setError('Test: Button is working! Code length: ' + codeContent.length);
              }}
              size="large"
            >
              Test Button
            </Button>
          </Box>
        </CardContent>
      </Card>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Analysis Results */}
      {suggestions && (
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
                      {suggestions.total_suggestions}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Total Suggestions
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="error">
                      {suggestions.priority_breakdown.critical || 0}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Critical
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="warning">
                      {suggestions.priority_breakdown.high || 0}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      High Priority
                    </Typography>
                  </Box>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center">
                    <Typography variant="h4" color="info">
                      {suggestions.estimated_total_effort}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Estimated Effort
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
              
              <Divider sx={{ my: 2 }} />
              
              <Typography variant="body1">
                {suggestions.summary}
              </Typography>
            </CardContent>
          </Card>

          {/* Suggestions List */}
          {suggestions.suggestions.length > 0 ? (
            <Box>
              <Typography variant="h6" gutterBottom>
                Refactoring Suggestions ({suggestions.suggestions.length})
              </Typography>
              
              {suggestions.suggestions.map((suggestion, index) => (
                <Accordion key={suggestion.id} sx={{ mb: 2 }}>
                  <AccordionSummary expandIcon={<ExpandMore />}>
                    <Box display="flex" alignItems="center" width="100%">
                      {getSeverityIcon(suggestion.priority)}
                      <Chip
                        label={suggestion.priority}
                        color={getSeverityColor(suggestion.priority) as any}
                        size="small"
                        sx={{ ml: 1, mr: 2 }}
                      />
                      <Box sx={{ flexGrow: 1 }}>
                        <Typography variant="subtitle1">
                          {suggestion.title}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          {suggestion.type} • Lines {suggestion.line_start}-{suggestion.line_end} • 
                          Confidence: {(suggestion.confidence * 100).toFixed(0)}%
                        </Typography>
                      </Box>
                      <Chip
                        label={suggestion.estimated_effort}
                        variant="outlined"
                        size="small"
                      />
                    </Box>
                  </AccordionSummary>
                  
                  <AccordionDetails>
                    <Grid container spacing={3}>
                      <Grid item xs={12}>
                        <Typography variant="body1" gutterBottom>
                          {suggestion.description}
                        </Typography>
                        <Typography variant="body2" color="text.secondary" paragraph>
                          {suggestion.explanation}
                        </Typography>
                        <Typography variant="body2" color="primary" gutterBottom>
                          <strong>Impact:</strong> {suggestion.estimated_impact}
                        </Typography>
                      </Grid>
                      
                      {/* Original Code */}
                      <Grid item xs={12} md={6}>
                        <Box>
                          <Box display="flex" alignItems="center" justifyContent="space-between" mb={1}>
                            <Typography variant="subtitle2">Original Code</Typography>
                            <Tooltip title="Copy to clipboard">
                              <IconButton
                                size="small"
                                onClick={() => copyToClipboard(suggestion.original_code)}
                              >
                                <ContentCopy fontSize="small" />
                              </IconButton>
                            </Tooltip>
                          </Box>
                          <Box sx={{ border: 1, borderColor: 'divider', borderRadius: 1, overflow: 'hidden' }}>
                            <SyntaxHighlighter
                              language={getLanguageFromPath(filePath)}
                              style={tomorrow}
                              customStyle={{ margin: 0, fontSize: '12px' }}
                            >
                              {suggestion.original_code}
                            </SyntaxHighlighter>
                          </Box>
                        </Box>
                      </Grid>
                      
                      {/* Suggested Code */}
                      <Grid item xs={12} md={6}>
                        <Box>
                          <Box display="flex" alignItems="center" justifyContent="space-between" mb={1}>
                            <Typography variant="subtitle2">Suggested Code</Typography>
                            <Box>
                              <Tooltip title="Copy to clipboard">
                                <IconButton
                                  size="small"
                                  onClick={() => copyToClipboard(suggestion.suggested_code)}
                                >
                                  <ContentCopy fontSize="small" />
                                </IconButton>
                              </Tooltip>
                              <Tooltip title="Apply refactoring">
                                <IconButton
                                  size="small"
                                  onClick={() => handleApplyRefactoring(suggestion)}
                                  disabled={applyingRefactoring === suggestion.id}
                                  color="primary"
                                >
                                  {applyingRefactoring === suggestion.id ? (
                                    <CircularProgress size={16} />
                                  ) : (
                                    <PlayArrow fontSize="small" />
                                  )}
                                </IconButton>
                              </Tooltip>
                            </Box>
                          </Box>
                          <Box sx={{ border: 1, borderColor: 'divider', borderRadius: 1, overflow: 'hidden' }}>
                            <SyntaxHighlighter
                              language={getLanguageFromPath(filePath)}
                              style={tomorrow}
                              customStyle={{ margin: 0, fontSize: '12px' }}
                            >
                              {suggestion.suggested_code}
                            </SyntaxHighlighter>
                          </Box>
                        </Box>
                      </Grid>
                      
                      <Grid item xs={12}>
                        <Button
                          variant="contained"
                          onClick={() => handleApplyRefactoring(suggestion)}
                          disabled={applyingRefactoring === suggestion.id}
                          startIcon={
                            applyingRefactoring === suggestion.id ? (
                              <CircularProgress size={20} />
                            ) : (
                              <PlayArrow />
                            )
                          }
                          sx={{ mt: 1 }}
                        >
                          {applyingRefactoring === suggestion.id ? 'Applying...' : 'Apply Refactoring'}
                        </Button>
                      </Grid>
                    </Grid>
                  </AccordionDetails>
                </Accordion>
              ))}
            </Box>
          ) : (
            <Alert severity="success">
              No refactoring suggestions found. Your code looks good!
            </Alert>
          )}
        </Box>
      )}
    </Box>
  );
};

export default RefactoringSuggestions;
