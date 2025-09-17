import * as vscode from 'vscode';
import { RefactoringService, RefactoringSuggestion } from '../services/refactoringService';

export class RefactoringSuggestionItem extends vscode.TreeItem {
    constructor(
        public readonly label: string,
        public readonly collapsibleState: vscode.TreeItemCollapsibleState,
        public readonly suggestion?: RefactoringSuggestion,
        public readonly description?: string,
        public readonly tooltip?: string,
        public readonly command?: vscode.Command
    ) {
        super(label, collapsibleState);
        this.description = description;
        this.tooltip = tooltip;
        this.command = command;
        this.contextValue = suggestion ? 'refactoringSuggestion' : 'category';
    }

    iconPath = new vscode.ThemeIcon('lightbulb');
}

export class RefactoringSuggestionsProvider implements vscode.TreeDataProvider<RefactoringSuggestionItem> {
    private _onDidChangeTreeData: vscode.EventEmitter<RefactoringSuggestionItem | undefined | null | void> = new vscode.EventEmitter<RefactoringSuggestionItem | undefined | null | void>();
    readonly onDidChangeTreeData: vscode.Event<RefactoringSuggestionItem | undefined | null | void> = this._onDidChangeTreeData.event;

    private suggestions: RefactoringSuggestion[] = [];

    constructor(private refactoringService: RefactoringService) {}

    refresh(): void {
        this._onDidChangeTreeData.fire();
    }

    updateData(suggestions: RefactoringSuggestion[]): void {
        this.suggestions = suggestions;
        this.refresh();
    }

    getTreeItem(element: RefactoringSuggestionItem): vscode.TreeItem {
        return element;
    }

    getChildren(element?: RefactoringSuggestionItem): Thenable<RefactoringSuggestionItem[]> {
        if (!this.suggestions || this.suggestions.length === 0) {
            return Promise.resolve([
                new RefactoringSuggestionItem(
                    'No suggestions available',
                    vscode.TreeItemCollapsibleState.None,
                    undefined,
                    'Analyze code to get suggestions',
                    'Right-click on code and select "Get Refactoring Suggestions"'
                )
            ]);
        }

        if (!element) {
            // Group suggestions by priority
            const groupedSuggestions = this.groupSuggestionsByPriority();
            const items: RefactoringSuggestionItem[] = [];

            // Add priority groups
            Object.entries(groupedSuggestions).forEach(([priority, suggestions]) => {
                if (suggestions.length > 0) {
                    const item = new RefactoringSuggestionItem(
                        `${priority.charAt(0).toUpperCase() + priority.slice(1)} Priority`,
                        vscode.TreeItemCollapsibleState.Expanded,
                        undefined,
                        `${suggestions.length} suggestions`,
                        `${suggestions.length} ${priority} priority refactoring suggestions`
                    );

                    // Set icon based on priority
                    if (priority === 'critical') {
                        item.iconPath = new vscode.ThemeIcon('error');
                    } else if (priority === 'high') {
                        item.iconPath = new vscode.ThemeIcon('warning');
                    } else if (priority === 'medium') {
                        item.iconPath = new vscode.ThemeIcon('info');
                    } else {
                        item.iconPath = new vscode.ThemeIcon('circle-outline');
                    }

                    items.push(item);
                }
            });

            return Promise.resolve(items);
        }

        // Child items for priority groups
        const priority = element.label.split(' ')[0].toLowerCase();
        const groupedSuggestions = this.groupSuggestionsByPriority();
        const prioritySuggestions = groupedSuggestions[priority] || [];

        const items = prioritySuggestions.map((suggestion, index) => {
            const item = new RefactoringSuggestionItem(
                suggestion.title,
                vscode.TreeItemCollapsibleState.None,
                suggestion,
                `${suggestion.type} - ${suggestion.estimated_effort}`,
                this.createTooltip(suggestion),
                {
                    command: 'intelligentRefactoring.showSuggestionDetails',
                    title: 'Show Details',
                    arguments: [suggestion]
                }
            );

            // Set icon based on refactoring type
            switch (suggestion.type) {
                case 'extract_method':
                    item.iconPath = new vscode.ThemeIcon('symbol-method');
                    break;
                case 'extract_class':
                    item.iconPath = new vscode.ThemeIcon('symbol-class');
                    break;
                case 'rename':
                    item.iconPath = new vscode.ThemeIcon('symbol-variable');
                    break;
                case 'simplify_conditional':
                    item.iconPath = new vscode.ThemeIcon('git-branch');
                    break;
                case 'remove_duplication':
                    item.iconPath = new vscode.ThemeIcon('copy');
                    break;
                default:
                    item.iconPath = new vscode.ThemeIcon('lightbulb');
            }

            return item;
        });

        return Promise.resolve(items);
    }

    private groupSuggestionsByPriority(): Record<string, RefactoringSuggestion[]> {
        const groups: Record<string, RefactoringSuggestion[]> = {
            critical: [],
            high: [],
            medium: [],
            low: []
        };

        this.suggestions.forEach(suggestion => {
            const priority = suggestion.priority.toLowerCase();
            if (groups[priority]) {
                groups[priority].push(suggestion);
            } else {
                groups.low.push(suggestion);
            }
        });

        return groups;
    }

    private createTooltip(suggestion: RefactoringSuggestion): string {
        return `${suggestion.description}

Type: ${suggestion.type}
Confidence: ${(suggestion.confidence * 100).toFixed(0)}%
Effort: ${suggestion.estimated_effort}
Impact: ${suggestion.estimated_impact}

File: ${suggestion.file_path}
Lines: ${suggestion.line_start}-${suggestion.line_end}

${suggestion.explanation}`;
    }

    // Method to get suggestion by ID (for commands)
    getSuggestionById(id: string): RefactoringSuggestion | undefined {
        return this.suggestions.find(s => s.id === id);
    }

    // Method to get all suggestions for a specific file
    getSuggestionsForFile(filePath: string): RefactoringSuggestion[] {
        return this.suggestions.filter(s => s.file_path === filePath);
    }

    // Method to get suggestions by type
    getSuggestionsByType(type: string): RefactoringSuggestion[] {
        return this.suggestions.filter(s => s.type === type);
    }
}
