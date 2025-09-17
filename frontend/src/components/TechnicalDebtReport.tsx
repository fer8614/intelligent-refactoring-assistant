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
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  LinearProgress,
  Divider,
} from '@mui/material';
import {
  Assessment,
  TrendingUp,
  AttachMoney,
  Schedule,
  Error,
  Warning,
  Info,
  CheckCircle,
} from '@mui/icons-material';
import { apiService, TechnicalDebtReport as TechnicalDebtReportType } from '../services/api';

const TechnicalDebtReport: React.FC = () => {
  const [repositoryPath, setRepositoryPath] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [debtReport, setDebtReport] = useState<TechnicalDebtReportType | null>(null);

  const handleGenerateReport = async () => {
    if (!repositoryPath.trim()) {
      setError('Please provide a repository path');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const result = await apiService.getTechnicalDebtMetrics(repositoryPath);
      setDebtReport(result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate technical debt report');
      console.error('Report generation failed:', err);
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

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  const getDebtCategoryColor = (category: string) => {
    const colors: { [key: string]: string } = {
      'high_complexity': '#f44336',
      'code_smell': '#ff9800',
      'duplication': '#2196f3',
      'naming': '#4caf50',
      'security': '#9c27b0',
      'performance': '#ff5722',
    };
    return colors[category] || '#757575';
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Technical Debt Report
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Comprehensive analysis of technical debt with business impact assessment
      </Typography>

      {/* Report Configuration */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Generate Report
          </Typography>
          
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={8}>
              <TextField
                fullWidth
                label="Repository Path"
                value={repositoryPath}
                onChange={(e) => setRepositoryPath(e.target.value)}
                placeholder="/path/to/your/repository"
                helperText="Enter the local path to your repository"
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <Button
                variant="contained"
                onClick={handleGenerateReport}
                disabled={loading || !repositoryPath.trim()}
                startIcon={loading ? <CircularProgress size={20} /> : <Assessment />}
                fullWidth
              >
                {loading ? 'Generating...' : 'Generate Report'}
              </Button>
            </Grid>
          </Grid>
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
              <Typography variant="h6">Generating Technical Debt Report...</Typography>
            </Box>
            <LinearProgress />
          </CardContent>
        </Card>
      )}

      {/* Technical Debt Report */}
      {debtReport && (
        <Box>
          {/* Executive Summary */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Executive Summary
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={3}>
                  <Box textAlign="center" p={2}>
                    <Schedule sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
                    <Typography variant="h4" color="primary">
                      {debtReport.total_debt_hours.toFixed(1)}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Total Debt Hours
                    </Typography>
                  </Box>
                </Grid>
                
                <Grid item xs={12} md={3}>
                  <Box textAlign="center" p={2}>
                    <AttachMoney sx={{ fontSize: 40, color: 'error.main', mb: 1 }} />
                    <Typography variant="h4" color="error">
                      {formatCurrency(debtReport.total_debt_cost)}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Estimated Cost
                    </Typography>
                  </Box>
                </Grid>
                
                <Grid item xs={12} md={3}>
                  <Box textAlign="center" p={2}>
                    <Error sx={{ fontSize: 40, color: 'warning.main', mb: 1 }} />
                    <Typography variant="h4" color="warning">
                      {debtReport.debt_items.filter(item => item.severity === 'critical' || item.severity === 'high').length}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      High Priority Items
                    </Typography>
                  </Box>
                </Grid>
                
                <Grid item xs={12} md={3}>
                  <Box textAlign="center" p={2}>
                    <TrendingUp sx={{ fontSize: 40, color: 'success.main', mb: 1 }} />
                    <Typography variant="h4" color="success">
                      {Object.keys(debtReport.debt_by_category).length}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Debt Categories
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>

          {/* Debt by Category */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Technical Debt by Category
              </Typography>
              
              <Grid container spacing={2}>
                {Object.entries(debtReport.debt_by_category).map(([category, hours]) => {
                  const percentage = (hours / debtReport.total_debt_hours) * 100;
                  return (
                    <Grid item xs={12} md={6} key={category}>
                      <Box sx={{ mb: 2 }}>
                        <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                          <Typography variant="body2" sx={{ textTransform: 'capitalize' }}>
                            {category.replace('_', ' ')}
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            {hours.toFixed(1)}h ({percentage.toFixed(1)}%)
                          </Typography>
                        </Box>
                        <LinearProgress
                          variant="determinate"
                          value={percentage}
                          sx={{
                            height: 8,
                            borderRadius: 4,
                            backgroundColor: 'grey.200',
                            '& .MuiLinearProgress-bar': {
                              backgroundColor: getDebtCategoryColor(category),
                            },
                          }}
                        />
                      </Box>
                    </Grid>
                  );
                })}
              </Grid>
            </CardContent>
          </Card>

          {/* Debt Items Table */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Technical Debt Items ({debtReport.debt_items.length})
              </Typography>
              
              <TableContainer component={Paper} variant="outlined">
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Priority</TableCell>
                      <TableCell>Title</TableCell>
                      <TableCell>File</TableCell>
                      <TableCell>Type</TableCell>
                      <TableCell align="right">Effort (hours)</TableCell>
                      <TableCell align="right">Cost</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {debtReport.debt_items.slice(0, 20).map((item) => (
                      <TableRow key={item.id} hover>
                        <TableCell>
                          <Box display="flex" alignItems="center">
                            {getSeverityIcon(item.severity)}
                            <Chip
                              label={item.severity}
                              color={getSeverityColor(item.severity) as any}
                              size="small"
                              sx={{ ml: 1 }}
                            />
                          </Box>
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2" sx={{ fontWeight: 500 }}>
                            {item.title}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {item.description.length > 100 
                              ? `${item.description.substring(0, 100)}...` 
                              : item.description}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2" sx={{ fontFamily: 'monospace', fontSize: '0.75rem' }}>
                            {item.file_path.split('/').pop()}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={item.debt_type}
                            variant="outlined"
                            size="small"
                          />
                        </TableCell>
                        <TableCell align="right">
                          <Typography variant="body2">
                            {item.estimated_cost.toFixed(1)}
                          </Typography>
                        </TableCell>
                        <TableCell align="right">
                          <Typography variant="body2">
                            {formatCurrency(item.estimated_cost * 100)}
                          </Typography>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
              
              {debtReport.debt_items.length > 20 && (
                <Typography variant="body2" color="text.secondary" sx={{ mt: 2, textAlign: 'center' }}>
                  Showing top 20 items. Total: {debtReport.debt_items.length} items
                </Typography>
              )}
            </CardContent>
          </Card>

          {/* Recommendations */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recommendations
              </Typography>
              
              {debtReport.recommendations.length > 0 ? (
                <Box component="ol" sx={{ pl: 2 }}>
                  {debtReport.recommendations.map((recommendation, index) => (
                    <Typography key={index} component="li" variant="body1" gutterBottom>
                      {recommendation}
                    </Typography>
                  ))}
                </Box>
              ) : (
                <Typography variant="body1" color="text.secondary">
                  No specific recommendations available.
                </Typography>
              )}
            </CardContent>
          </Card>

          {/* Business Impact */}
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Business Impact Analysis
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle2" gutterBottom>
                    Risk Assessment
                  </Typography>
                  <Typography variant="body2" paragraph>
                    The current technical debt represents {debtReport.total_debt_hours.toFixed(1)} hours 
                    of development effort, equivalent to approximately {(debtReport.total_debt_hours / 40).toFixed(1)} 
                    weeks of full-time development work.
                  </Typography>
                  
                  <Typography variant="body2" paragraph>
                    <strong>High-risk areas:</strong> 
                    {debtReport.debt_items.filter(item => item.severity === 'critical').length} critical issues 
                    and {debtReport.debt_items.filter(item => item.severity === 'high').length} high-priority issues 
                    require immediate attention to prevent potential production failures.
                  </Typography>
                </Grid>
                
                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle2" gutterBottom>
                    ROI Calculation
                  </Typography>
                  <Typography variant="body2" paragraph>
                    <strong>Investment Required:</strong> {formatCurrency(debtReport.total_debt_cost)}
                  </Typography>
                  
                  <Typography variant="body2" paragraph>
                    <strong>Expected Benefits:</strong>
                  </Typography>
                  <Box component="ul" sx={{ pl: 2, mt: 1 }}>
                    <Typography component="li" variant="body2">
                      Reduced development velocity impact: 15-25% improvement
                    </Typography>
                    <Typography component="li" variant="body2">
                      Lower bug rate: 20-30% reduction in production issues
                    </Typography>
                    <Typography component="li" variant="body2">
                      Improved developer satisfaction and retention
                    </Typography>
                    <Typography component="li" variant="body2">
                      Enhanced system reliability and maintainability
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Box>
      )}
    </Box>
  );
};

export default TechnicalDebtReport;
