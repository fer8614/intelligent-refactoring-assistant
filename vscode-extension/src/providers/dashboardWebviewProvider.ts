import * as vscode from 'vscode';
import { RefactoringService } from '../services/refactoringService';

export class DashboardWebviewProvider implements vscode.WebviewViewProvider {
    public static readonly viewType = 'intelligentRefactoring.dashboard';

    private _view?: vscode.WebviewView;

    constructor(
        private readonly _extensionUri: vscode.Uri,
        private refactoringService: RefactoringService
    ) {}

    public resolveWebviewView(
        webviewView: vscode.WebviewView,
        context: vscode.WebviewViewResolveContext,
        _token: vscode.CancellationToken,
    ) {
        this._view = webviewView;

        webviewView.webview.options = {
            enableScripts: true,
            localResourceRoots: [this._extensionUri]
        };

        webviewView.webview.html = this._getHtmlForWebview(webviewView.webview);

        // Handle messages from the webview
        webviewView.webview.onDidReceiveMessage(async (data) => {
            switch (data.type) {
                case 'analyzeWorkspace':
                    vscode.commands.executeCommand('intelligentRefactoring.analyzeWorkspace');
                    break;
                case 'analyzeFile':
                    vscode.commands.executeCommand('intelligentRefactoring.analyzeFile');
                    break;
                case 'showTechnicalDebt':
                    vscode.commands.executeCommand('intelligentRefactoring.showTechnicalDebt');
                    break;
                case 'refreshData':
                    await this.refreshDashboard();
                    break;
                case 'openSettings':
                    vscode.commands.executeCommand('workbench.action.openSettings', 'intelligentRefactoring');
                    break;
            }
        });

        // Initial load
        this.refreshDashboard();
    }

    private async refreshDashboard() {
        if (!this._view) {
            return;
        }

        try {
            // Check backend health
            const isHealthy = await this.refactoringService.checkHealth();
            
            let statusData = {
                backendStatus: isHealthy ? 'healthy' : 'disconnected',
                lastUpdate: new Date().toLocaleString()
            };

            if (isHealthy) {
                try {
                    const status = await this.refactoringService.getStatus();
                    statusData = { ...statusData, ...status };
                } catch (error) {
                    console.error('Failed to get detailed status:', error);
                }
            }

            this._view.webview.postMessage({
                type: 'updateStatus',
                data: statusData
            });

        } catch (error) {
            console.error('Failed to refresh dashboard:', error);
            this._view.webview.postMessage({
                type: 'updateStatus',
                data: {
                    backendStatus: 'error',
                    error: error.toString(),
                    lastUpdate: new Date().toLocaleString()
                }
            });
        }
    }

    private _getHtmlForWebview(webview: vscode.Webview) {
        // Get the local path to main script run in the webview
        const scriptUri = webview.asWebviewUri(vscode.Uri.joinPath(this._extensionUri, 'media', 'dashboard.js'));
        const styleUri = webview.asWebviewUri(vscode.Uri.joinPath(this._extensionUri, 'media', 'dashboard.css'));

        // Use a nonce to only allow specific scripts to be run
        const nonce = getNonce();

        return `<!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src ${webview.cspSource} 'unsafe-inline'; script-src 'nonce-${nonce}';">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <link href="${styleUri}" rel="stylesheet">
                <title>Intelligent Refactoring Dashboard</title>
            </head>
            <body>
                <div class="dashboard">
                    <header class="dashboard-header">
                        <h1>🚀 Intelligent Refactoring</h1>
                        <button id="refreshBtn" class="btn btn-secondary">🔄 Refresh</button>
                    </header>

                    <div class="status-section">
                        <h2>📊 Status</h2>
                        <div id="statusIndicator" class="status-indicator">
                            <div class="status-dot"></div>
                            <span id="statusText">Checking...</span>
                        </div>
                        <div id="lastUpdate" class="last-update"></div>
                    </div>

                    <div class="actions-section">
                        <h2>⚡ Quick Actions</h2>
                        <div class="action-buttons">
                            <button id="analyzeWorkspaceBtn" class="btn btn-primary">
                                📁 Analyze Workspace
                            </button>
                            <button id="analyzeFileBtn" class="btn btn-primary">
                                📄 Analyze Current File
                            </button>
                            <button id="technicalDebtBtn" class="btn btn-secondary">
                                💰 Technical Debt Report
                            </button>
                            <button id="settingsBtn" class="btn btn-secondary">
                                ⚙️ Settings
                            </button>
                        </div>
                    </div>

                    <div class="metrics-section">
                        <h2>📈 Metrics</h2>
                        <div id="metricsContainer" class="metrics-grid">
                            <div class="metric-card">
                                <div class="metric-value" id="filesAnalyzed">-</div>
                                <div class="metric-label">Files Analyzed</div>
                            </div>
                            <div class="metric-card">
                                <div class="metric-value" id="issuesFound">-</div>
                                <div class="metric-label">Issues Found</div>
                            </div>
                            <div class="metric-card">
                                <div class="metric-value" id="suggestions">-</div>
                                <div class="metric-label">Suggestions</div>
                            </div>
                            <div class="metric-card">
                                <div class="metric-value" id="debtHours">-</div>
                                <div class="metric-label">Debt Hours</div>
                            </div>
                        </div>
                    </div>

                    <div class="info-section">
                        <h2>ℹ️ Information</h2>
                        <div class="info-content">
                            <p>The Intelligent Refactoring Assistant helps you:</p>
                            <ul>
                                <li>🔍 Analyze code quality and technical debt</li>
                                <li>💡 Get AI-powered refactoring suggestions</li>
                                <li>📊 Track metrics and improvements over time</li>
                                <li>⚡ Apply refactoring with one click</li>
                            </ul>
                            
                            <div class="tips">
                                <h3>💡 Tips</h3>
                                <ul>
                                    <li>Right-click on code for quick refactoring suggestions</li>
                                    <li>Use Ctrl+Shift+P to access all commands</li>
                                    <li>Check the sidebar panels for detailed analysis</li>
                                    <li>Enable auto-analysis in settings for real-time feedback</li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>

                <script nonce="${nonce}" src="${scriptUri}"></script>
            </body>
            </html>`;
    }
}

function getNonce() {
    let text = '';
    const possible = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
    for (let i = 0; i < 32; i++) {
        text += possible.charAt(Math.floor(Math.random() * possible.length));
    }
    return text;
}
