import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { AppBar, Toolbar, Typography, Container, Tabs, Tab, Box } from '@mui/material';
import CodeIcon from '@mui/icons-material/Code';

import Dashboard from './components/Dashboard';
import RepositoryAnalysis from './components/RepositoryAnalysis';
import RefactoringSuggestions from './components/RefactoringSuggestions';
import TechnicalDebtReport from './components/TechnicalDebtReport';
import IndividualFileAnalysis from './components/IndividualFileAnalysis';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 600,
    },
    h6: {
      fontWeight: 500,
    },
  },
});

function NavigationTabs() {
  const location = useLocation();
  
  const getTabValue = () => {
    switch (location.pathname) {
      case '/': return 0;
      case '/analysis': return 1;
      case '/suggestions': return 2;
      case '/file-analysis': return 3;
      case '/debt-report': return 4;
      default: return 0;
    }
  };

  return (
    <Box sx={{ borderBottom: 1, borderColor: 'divider', bgcolor: 'background.paper' }}>
      <Tabs value={getTabValue()} aria-label="navigation tabs">
        <Tab label="Dashboard" component={Link} to="/" />
        <Tab label="Repository Analysis" component={Link} to="/analysis" />
        <Tab label="Contextual Refactoring" component={Link} to="/suggestions" />
        <Tab label="File Analysis" component={Link} to="/file-analysis" />
        <Tab label="Technical Debt" component={Link} to="/debt-report" />
      </Tabs>
    </Box>
  );
}

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <div className="app">
          <AppBar position="static" elevation={1}>
            <Toolbar>
              <CodeIcon sx={{ mr: 2 }} />
              <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
                Intelligent Refactoring Assistant
              </Typography>
            </Toolbar>
          </AppBar>
          
          <NavigationTabs />
          
          <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/analysis" element={<RepositoryAnalysis />} />
              <Route path="/suggestions" element={<RefactoringSuggestions />} />
              <Route path="/file-analysis" element={<IndividualFileAnalysis />} />
              <Route path="/debt-report" element={<TechnicalDebtReport />} />
            </Routes>
          </Container>
        </div>
      </Router>
    </ThemeProvider>
  );
}

export default App;
