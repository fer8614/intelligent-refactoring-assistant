import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  Box,
  Alert,
  CircularProgress,
  Chip,
  LinearProgress,
} from '@mui/material';
import {
  Analytics,
  BugReport,
  Code,
  TrendingUp,
  Assessment,
  CloudUpload,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { apiService, CodeQualityMetrics } from '../services/api';

interface DashboardStats {
  totalRepositories: number;
  totalIssues: number;
  resolvedIssues: number;
  technicalDebtHours: number;
}

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [serviceStatus, setServiceStatus] = useState<any>(null);
  const [stats, setStats] = useState<DashboardStats>({
    totalRepositories: 0,
    totalIssues: 0,
    resolvedIssues: 0,
    technicalDebtHours: 0,
  });

  useEffect(() => {
    checkServiceStatus();
  }, []);

  const checkServiceStatus = async () => {
    try {
      setLoading(true);
      const status = await apiService.getServiceStatus();
      setServiceStatus(status);
      setError(null);
    } catch (err) {
      setError('Failed to connect to the backend service. Please ensure the server is running.');
      console.error('Service status check failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyzeRepository = () => {
    navigate('/analysis');
  };

  const handleViewSuggestions = () => {
    navigate('/suggestions');
  };

  const handleViewDebtReport = () => {
    navigate('/debt-report');
  };

  const handleAnalyzeFile = () => {
    navigate('/file-analysis');
  };

  const getServiceStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return 'success';
      case 'warning':
        return 'warning';
      case 'error':
        return 'error';
      default:
        return 'default';
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Dashboard
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Welcome to the Intelligent Refactoring Assistant
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
          <Button onClick={checkServiceStatus} sx={{ ml: 2 }}>
            Retry
          </Button>
        </Alert>
      )}

      {serviceStatus && (
        <Alert severity="info" sx={{ mb: 3 }}>
          Service Status: {serviceStatus.status} | Version: {serviceStatus.version}
          {serviceStatus.services && (
            <Box sx={{ mt: 1 }}>
              {Object.entries(serviceStatus.services).map(([service, status]) => (
                <Chip
                  key={service}
                  label={`${service}: ${status}`}
                  color={getServiceStatusColor(status as string)}
                  size="small"
                  sx={{ mr: 1, mb: 1 }}
                />
              ))}
            </Box>
          )}
        </Alert>
      )}

      {/* Quick Actions */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                <Analytics color="primary" sx={{ mr: 1 }} />
                <Typography variant="h6">Analyze Repository</Typography>
              </Box>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Upload or specify a repository path to get comprehensive code analysis and refactoring suggestions.
              </Typography>
              <Button
                variant="contained"
                fullWidth
                onClick={handleAnalyzeRepository}
                sx={{ mt: 2 }}
              >
                Start Analysis
              </Button>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                <Code color="primary" sx={{ mr: 1 }} />
                <Typography variant="h6">Contextual Refactoring</Typography>
              </Box>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Get contextual refactoring suggestions that consider your entire project to ensure safe changes.
              </Typography>
              <Button
                variant="contained"
                fullWidth
                onClick={handleViewSuggestions}
                sx={{ mt: 2 }}
              >
                View Suggestions
              </Button>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                <BugReport color="primary" sx={{ mr: 1 }} />
                <Typography variant="h6">File Analysis</Typography>
              </Box>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Analyze individual files for refactoring opportunities with AI-powered suggestions and metrics.
              </Typography>
              <Button
                variant="contained"
                fullWidth
                onClick={handleAnalyzeFile}
                sx={{ mt: 2 }}
              >
                Analyze File
              </Button>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" mb={2}>
                <Assessment color="primary" sx={{ mr: 1 }} />
                <Typography variant="h6">Technical Debt Report</Typography>
              </Box>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Get detailed technical debt analysis with business impact and ROI calculations.
              </Typography>
              <Button
                variant="contained"
                fullWidth
                onClick={handleViewDebtReport}
                sx={{ mt: 2 }}
              >
                View Report
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Statistics Overview */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="text.secondary" gutterBottom>
                    Total Repositories
                  </Typography>
                  <Typography variant="h4">
                    {stats.totalRepositories}
                  </Typography>
                </Box>
                <CloudUpload color="primary" />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="text.secondary" gutterBottom>
                    Issues Found
                  </Typography>
                  <Typography variant="h4">
                    {stats.totalIssues}
                  </Typography>
                </Box>
                <BugReport color="error" />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="text.secondary" gutterBottom>
                    Issues Resolved
                  </Typography>
                  <Typography variant="h4">
                    {stats.resolvedIssues}
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={stats.totalIssues > 0 ? (stats.resolvedIssues / stats.totalIssues) * 100 : 0}
                    sx={{ mt: 1 }}
                  />
                </Box>
                <TrendingUp color="success" />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="text.secondary" gutterBottom>
                    Technical Debt
                  </Typography>
                  <Typography variant="h4">
                    {stats.technicalDebtHours}h
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Estimated effort
                  </Typography>
                </Box>
                <Assessment color="warning" />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Getting Started Guide */}
      <Card sx={{ mt: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Getting Started
          </Typography>
          <Typography variant="body1" paragraph>
            Welcome to the Intelligent Refactoring Assistant! Here's how to get started:
          </Typography>
          <Box component="ol" sx={{ pl: 2 }}>
            <Typography component="li" variant="body2" gutterBottom>
              <strong>Analyze a Repository:</strong> Click "Start Analysis" to upload a repository or specify a local path for analysis.
            </Typography>
            <Typography component="li" variant="body2" gutterBottom>
              <strong>Review Contextual Suggestions:</strong> Our AI analyzes your entire project to provide safe, context-aware refactoring suggestions.
            </Typography>
            <Typography component="li" variant="body2" gutterBottom>
              <strong>Apply Safe Refactoring:</strong> Apply suggestions that are validated to not break your project's functionality.
            </Typography>
            <Typography component="li" variant="body2" gutterBottom>
              <strong>Monitor Progress:</strong> Track your code quality improvements over time with detailed reports.
            </Typography>
          </Box>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Dashboard;
