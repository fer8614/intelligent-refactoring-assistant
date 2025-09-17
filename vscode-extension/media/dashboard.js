// Dashboard JavaScript for VS Code Extension Webview

(function() {
    const vscode = acquireVsCodeApi();
    
    // DOM elements
    const refreshBtn = document.getElementById('refreshBtn');
    const analyzeWorkspaceBtn = document.getElementById('analyzeWorkspaceBtn');
    const analyzeFileBtn = document.getElementById('analyzeFileBtn');
    const technicalDebtBtn = document.getElementById('technicalDebtBtn');
    const settingsBtn = document.getElementById('settingsBtn');
    
    const statusIndicator = document.getElementById('statusIndicator');
    const statusText = document.getElementById('statusText');
    const statusDot = statusIndicator.querySelector('.status-dot');
    const lastUpdate = document.getElementById('lastUpdate');
    
    const filesAnalyzed = document.getElementById('filesAnalyzed');
    const issuesFound = document.getElementById('issuesFound');
    const suggestions = document.getElementById('suggestions');
    const debtHours = document.getElementById('debtHours');

    // Event listeners
    refreshBtn.addEventListener('click', () => {
        vscode.postMessage({ type: 'refreshData' });
        showLoading();
    });

    analyzeWorkspaceBtn.addEventListener('click', () => {
        vscode.postMessage({ type: 'analyzeWorkspace' });
        showLoading();
    });

    analyzeFileBtn.addEventListener('click', () => {
        vscode.postMessage({ type: 'analyzeFile' });
    });

    technicalDebtBtn.addEventListener('click', () => {
        vscode.postMessage({ type: 'showTechnicalDebt' });
    });

    settingsBtn.addEventListener('click', () => {
        vscode.postMessage({ type: 'openSettings' });
    });

    // Listen for messages from the extension
    window.addEventListener('message', event => {
        const message = event.data;
        
        switch (message.type) {
            case 'updateStatus':
                updateStatus(message.data);
                hideLoading();
                break;
            case 'updateMetrics':
                updateMetrics(message.data);
                break;
            case 'showError':
                showError(message.data.message);
                hideLoading();
                break;
            case 'showSuccess':
                showSuccess(message.data.message);
                hideLoading();
                break;
        }
    });

    // Functions
    function updateStatus(data) {
        const { backendStatus, lastUpdate: updateTime, error } = data;
        
        // Update status indicator
        statusDot.className = 'status-dot';
        
        switch (backendStatus) {
            case 'healthy':
                statusDot.classList.add('healthy');
                statusText.textContent = 'Backend Connected';
                break;
            case 'disconnected':
                statusDot.classList.add('error');
                statusText.textContent = 'Backend Disconnected';
                break;
            case 'error':
                statusDot.classList.add('error');
                statusText.textContent = 'Connection Error';
                if (error) {
                    showError(`Backend Error: ${error}`);
                }
                break;
            default:
                statusDot.classList.add('warning');
                statusText.textContent = 'Unknown Status';
        }
        
        // Update last update time
        if (updateTime) {
            lastUpdate.textContent = `Last updated: ${updateTime}`;
        }
        
        // Update metrics if available
        if (data.services) {
            updateServiceStatus(data.services);
        }
        
        // Update additional metrics
        if (data.total_files_analyzed !== undefined) {
            filesAnalyzed.textContent = data.total_files_analyzed;
        }
        if (data.issues_found !== undefined) {
            issuesFound.textContent = Array.isArray(data.issues_found) ? data.issues_found.length : data.issues_found;
        }
        if (data.refactoring_suggestions !== undefined) {
            suggestions.textContent = Array.isArray(data.refactoring_suggestions) ? data.refactoring_suggestions.length : data.refactoring_suggestions;
        }
        if (data.technical_debt_report && data.technical_debt_report.total_debt_hours !== undefined) {
            debtHours.textContent = `${data.technical_debt_report.total_debt_hours.toFixed(1)}h`;
        }
    }

    function updateServiceStatus(services) {
        // Could add individual service status indicators here
        console.log('Services status:', services);
    }

    function updateMetrics(data) {
        if (data.filesAnalyzed !== undefined) {
            filesAnalyzed.textContent = data.filesAnalyzed;
        }
        if (data.issuesFound !== undefined) {
            issuesFound.textContent = data.issuesFound;
        }
        if (data.suggestions !== undefined) {
            suggestions.textContent = data.suggestions;
        }
        if (data.debtHours !== undefined) {
            debtHours.textContent = `${data.debtHours}h`;
        }
    }

    function showLoading() {
        document.querySelector('.dashboard').classList.add('loading');
        refreshBtn.disabled = true;
        refreshBtn.textContent = '🔄 Loading...';
    }

    function hideLoading() {
        document.querySelector('.dashboard').classList.remove('loading');
        refreshBtn.disabled = false;
        refreshBtn.textContent = '🔄 Refresh';
    }

    function showError(message) {
        removeExistingMessages();
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error';
        errorDiv.textContent = message;
        document.querySelector('.status-section').appendChild(errorDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentNode) {
                errorDiv.parentNode.removeChild(errorDiv);
            }
        }, 5000);
    }

    function showSuccess(message) {
        removeExistingMessages();
        const successDiv = document.createElement('div');
        successDiv.className = 'success';
        successDiv.textContent = message;
        document.querySelector('.status-section').appendChild(successDiv);
        
        // Auto-remove after 3 seconds
        setTimeout(() => {
            if (successDiv.parentNode) {
                successDiv.parentNode.removeChild(successDiv);
            }
        }, 3000);
    }

    function removeExistingMessages() {
        const existing = document.querySelectorAll('.error, .success');
        existing.forEach(el => {
            if (el.parentNode) {
                el.parentNode.removeChild(el);
            }
        });
    }

    // Utility functions
    function formatNumber(num) {
        if (num === undefined || num === null) return '-';
        if (typeof num !== 'number') return num;
        
        if (num >= 1000000) {
            return (num / 1000000).toFixed(1) + 'M';
        } else if (num >= 1000) {
            return (num / 1000).toFixed(1) + 'K';
        }
        return num.toString();
    }

    function formatTime(hours) {
        if (hours === undefined || hours === null) return '-';
        if (typeof hours !== 'number') return hours;
        
        if (hours < 1) {
            return `${Math.round(hours * 60)}m`;
        } else if (hours >= 24) {
            return `${(hours / 24).toFixed(1)}d`;
        }
        return `${hours.toFixed(1)}h`;
    }

    // Initialize
    function init() {
        console.log('Dashboard initialized');
        
        // Request initial data
        vscode.postMessage({ type: 'refreshData' });
        
        // Set up periodic refresh (every 30 seconds)
        setInterval(() => {
            vscode.postMessage({ type: 'refreshData' });
        }, 30000);
    }

    // Start the dashboard
    init();

})();
