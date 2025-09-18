import * as vscode from 'vscode';
import { RefactoringService } from './services/refactoringService';
import { TechnicalDebtProvider } from './providers/technicalDebtProvider';
import { RefactoringSuggestionsProvider } from './providers/refactoringSuggestionsProvider';
import { RefactoringCodeActionProvider } from './providers/codeActionProvider';
import { RefactoringHoverProvider } from './providers/hoverProvider';
import { DashboardWebviewProvider } from './providers/dashboardWebviewProvider';

let refactoringService: RefactoringService;
let technicalDebtProvider: TechnicalDebtProvider;
let refactoringSuggestionsProvider: RefactoringSuggestionsProvider;

export function activate(context: vscode.ExtensionContext) {
    console.log('Intelligent Refactoring Assistant is now active!');

    // Initialize services
    refactoringService = new RefactoringService();
    technicalDebtProvider = new TechnicalDebtProvider(refactoringService);
    refactoringSuggestionsProvider = new RefactoringSuggestionsProvider(refactoringService);

    // Register tree data providers
    vscode.window.registerTreeDataProvider('intelligentRefactoring.technicalDebt', technicalDebtProvider);
    vscode.window.registerTreeDataProvider('intelligentRefactoring.refactoringSuggestions', refactoringSuggestionsProvider);

    // Register webview provider for dashboard
    const dashboardProvider = new DashboardWebviewProvider(context.extensionUri, refactoringService);
    context.subscriptions.push(
        vscode.window.registerWebviewViewProvider('intelligentRefactoring.dashboard', dashboardProvider)
    );

    // Register code action provider
    const codeActionProvider = new RefactoringCodeActionProvider(refactoringService);
    context.subscriptions.push(
        vscode.languages.registerCodeActionsProvider(
            { scheme: 'file', language: '*' },
            codeActionProvider
        )
    );

    // Register hover provider
    const hoverProvider = new RefactoringHoverProvider(refactoringService);
    context.subscriptions.push(
        vscode.languages.registerHoverProvider(
            { scheme: 'file', language: '*' },
            hoverProvider
        )
    );

    // Register commands
    const commands = [
        vscode.commands.registerCommand('intelligentRefactoring.analyzeWorkspace', analyzeWorkspace),
        vscode.commands.registerCommand('intelligentRefactoring.analyzeFile', analyzeCurrentFile),
        vscode.commands.registerCommand('intelligentRefactoring.showTechnicalDebt', showTechnicalDebt),
        vscode.commands.registerCommand('intelligentRefactoring.suggestRefactoring', suggestRefactoring),
        vscode.commands.registerCommand('intelligentRefactoring.openDashboard', openDashboard),
        vscode.commands.registerCommand('intelligentRefactoring.applyRefactoring', applyRefactoring),
        vscode.commands.registerCommand('intelligentRefactoring.refreshTechnicalDebt', () => technicalDebtProvider.refresh()),
        vscode.commands.registerCommand('intelligentRefactoring.refreshSuggestions', () => refactoringSuggestionsProvider.refresh())
    ];

    context.subscriptions.push(...commands);

    // Set context for when extension is activated
    vscode.commands.executeCommand('setContext', 'intelligentRefactoring.activated', true);

    // Auto-analyze on file save if enabled
    const autoAnalyzeDisposable = vscode.workspace.onDidSaveTextDocument(async (document) => {
        const config = vscode.workspace.getConfiguration('intelligentRefactoring');
        if (config.get('autoAnalyze')) {
            await analyzeDocument(document);
        }
    });

    context.subscriptions.push(autoAnalyzeDisposable);

    // Show welcome message
    vscode.window.showInformationMessage(
        'Intelligent Refactoring Assistant is ready! Right-click on files to analyze or use the Command Palette.',
        'Open Dashboard'
    ).then(selection => {
        if (selection === 'Open Dashboard') {
            openDashboard();
        }
    });

    // Register command: Analyze Workspace (Contextual)
    const analyzeWorkspaceCommand = vscode.commands.registerCommand(
        'intelligentRefactoring.analyzeWorkspace',
        async () => {
            const workspaceFolders = vscode.workspace.workspaceFolders;
            if (!workspaceFolders) {
                vscode.window.showErrorMessage('No workspace folder is open');
                return;
            }

            const workspacePath = workspaceFolders[0].uri.fsPath;
            
            await vscode.window.withProgress({
                location: vscode.ProgressLocation.Notification,
                title: "Performing contextual analysis of workspace...",
                cancellable: false
            }, async (progress) => {
                try {
                    progress.report({ increment: 0, message: "Starting contextual analysis..." });
                    
                    // Use new contextual analysis
                    const contextualResult = await refactoringService.getContextualRefactoringSuggestions(workspacePath);
                    
                    progress.report({ increment: 30, message: "Analyzing dependencies..." });
                    
                    // Analyze dependencies
                    const dependencyResult = await refactoringService.analyzeDependencies(workspacePath);
                    
                    progress.report({ increment: 60, message: "Processing results..." });
                    
                    // Update providers with contextual data
                    if (contextualResult) {
                        const allSuggestions = Object.values(contextualResult.suggestions_by_priority).flat();
                        refactoringSuggestionsProvider.updateData(allSuggestions);
                        
                        // Show contextual summary
                        const summary = `Contextual Analysis Complete!\n` +
                                      `• ${contextualResult.total_suggestions} refactoring opportunities found\n` +
                                      `• ${contextualResult.safe_suggestions} can be applied automatically\n` +
                                      `• ${contextualResult.risky_suggestions} require manual review\n` +
                                      `• Estimated effort: ${contextualResult.estimated_total_effort}\n` +
                                      `• Code quality score: ${contextualResult.project_metrics?.code_quality_score || 'N/A'}`;
                        
                        vscode.window.showInformationMessage(summary, 'View Details', 'Open Dashboard')
                            .then(selection => {
                                if (selection === 'Open Dashboard') {
                                    vscode.commands.executeCommand('intelligentRefactoring.openDashboard');
                                }
                            });
                    }
                    
                    progress.report({ increment: 100, message: "Contextual analysis complete!" });
                    
                } catch (error) {
                    vscode.window.showErrorMessage(`Contextual analysis failed: ${error}`);
                }
            });
        }
    );
}

async function analyzeWorkspace() {
    const workspaceFolders = vscode.workspace.workspaceFolders;
    if (!workspaceFolders) {
        vscode.window.showErrorMessage('No workspace folder is open');
        return;
    }

    const workspacePath = workspaceFolders[0].uri.fsPath;
    
    try {
        vscode.window.withProgress({
            location: vscode.ProgressLocation.Notification,
            title: "Analyzing workspace...",
            cancellable: false
        }, async (progress) => {
            progress.report({ increment: 0, message: "Starting analysis..." });
            
            const result = await refactoringService.analyzeRepository(workspacePath);
            
            progress.report({ increment: 50, message: "Processing results..." });
            
            // Update providers with new data
            technicalDebtProvider.updateData(result.technical_debt_report);
            refactoringSuggestionsProvider.updateData(result.refactoring_suggestions);
            
            progress.report({ increment: 100, message: "Analysis complete!" });
            
            vscode.window.showInformationMessage(
                `Analysis complete! Found ${result.issues_found.length} issues and ${result.refactoring_suggestions.length} suggestions.`,
                'View Results'
            ).then(selection => {
                if (selection === 'View Results') {
                    openDashboard();
                }
            });
        });
    } catch (error) {
        vscode.window.showErrorMessage(`Analysis failed: ${error}`);
    }
}

async function analyzeCurrentFile() {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showErrorMessage('No active editor');
        return;
    }

    await analyzeDocument(editor.document);
}

async function analyzeDocument(document: vscode.TextDocument) {
    if (document.uri.scheme !== 'file') {
        return;
    }

    try {
        const content = document.getText();
        const result = await refactoringService.getRefactoringSuggestions({
            code_content: content,
            file_path: document.fileName
        });

        // Show results in a quick pick
        if (result.suggestions.length > 0) {
            const items = result.suggestions.map(suggestion => ({
                label: suggestion.title,
                description: suggestion.description,
                detail: `${suggestion.type} - ${suggestion.estimated_effort}`,
                suggestion: suggestion
            }));

            const selected = await vscode.window.showQuickPick(items, {
                placeHolder: 'Select a refactoring suggestion to apply'
            });

            if (selected) {
                await applyRefactoring(selected.suggestion);
            }
        } else {
            vscode.window.showInformationMessage('No refactoring suggestions found for this file.');
        }
    } catch (error) {
        vscode.window.showErrorMessage(`File analysis failed: ${error}`);
    }
}

async function showTechnicalDebt() {
    const workspaceFolders = vscode.workspace.workspaceFolders;
    if (!workspaceFolders) {
        vscode.window.showErrorMessage('No workspace folder is open');
        return;
    }

    try {
        const workspacePath = workspaceFolders[0].uri.fsPath;
        const debtReport = await refactoringService.getTechnicalDebtMetrics(workspacePath);
        
        technicalDebtProvider.updateData(debtReport);
        
        // Show summary
        const totalCost = debtReport.total_debt_cost || 0;
        const totalHours = debtReport.total_debt_hours || 0;
        
        vscode.window.showInformationMessage(
            `Technical Debt: ${totalHours.toFixed(1)} hours ($${totalCost.toFixed(0)})`,
            'View Details'
        ).then(selection => {
            if (selection === 'View Details') {
                openDashboard();
            }
        });
    } catch (error) {
        vscode.window.showErrorMessage(`Failed to get technical debt metrics: ${error}`);
    }
}

async function suggestRefactoring() {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showErrorMessage('No active editor');
        return;
    }

    const selection = editor.selection;
    const selectedText = editor.document.getText(selection);
    
    if (!selectedText) {
        vscode.window.showErrorMessage('Please select some code to get refactoring suggestions');
        return;
    }

    try {
        const result = await refactoringService.getRefactoringSuggestions({
            code_content: selectedText,
            file_path: editor.document.fileName
        });

        if (result.suggestions.length > 0) {
            refactoringSuggestionsProvider.updateData(result.suggestions);
            vscode.window.showInformationMessage(`Found ${result.suggestions.length} refactoring suggestions`);
        } else {
            vscode.window.showInformationMessage('No refactoring suggestions found for the selected code');
        }
    } catch (error) {
        vscode.window.showErrorMessage(`Failed to get refactoring suggestions: ${error}`);
    }
}

async function applyRefactoring(suggestion?: any) {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showErrorMessage('No active editor');
        return;
    }

    if (!suggestion) {
        vscode.window.showErrorMessage('No refactoring suggestion provided');
        return;
    }

    try {
        const result = await refactoringService.applyRefactoring({
            code_content: editor.document.getText(),
            file_path: editor.document.fileName,
            refactoring_id: suggestion.id,
            auto_commit: false
        });

        if (result.success) {
            // Apply the refactored code to the editor
            const edit = new vscode.WorkspaceEdit();
            const fullRange = new vscode.Range(
                editor.document.positionAt(0),
                editor.document.positionAt(editor.document.getText().length)
            );
            edit.replace(editor.document.uri, fullRange, result.refactored_code);
            
            await vscode.workspace.applyEdit(edit);
            
            vscode.window.showInformationMessage(
                `Refactoring applied successfully! ${result.changes_made?.length || 0} changes made.`
            );
        } else {
            vscode.window.showErrorMessage(`Failed to apply refactoring: ${result.message}`);
        }
    } catch (error) {
        vscode.window.showErrorMessage(`Failed to apply refactoring: ${error}`);
    }
}

function openDashboard() {
    // This will be implemented with the webview provider
    vscode.commands.executeCommand('workbench.view.extension.intelligentRefactoring');
}

export function deactivate() {
    console.log('Intelligent Refactoring Assistant is now deactivated');
}
