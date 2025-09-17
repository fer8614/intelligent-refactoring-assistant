import * as vscode from 'vscode';
import { RefactoringService, TechnicalDebtReport } from '../services/refactoringService';

export class TechnicalDebtItem extends vscode.TreeItem {
    constructor(
        public readonly label: string,
        public readonly collapsibleState: vscode.TreeItemCollapsibleState,
        public readonly description?: string,
        public readonly tooltip?: string,
        public readonly command?: vscode.Command
    ) {
        super(label, collapsibleState);
        this.description = description;
        this.tooltip = tooltip;
        this.command = command;
    }

    iconPath = new vscode.ThemeIcon('warning');
}

export class TechnicalDebtProvider implements vscode.TreeDataProvider<TechnicalDebtItem> {
    private _onDidChangeTreeData: vscode.EventEmitter<TechnicalDebtItem | undefined | null | void> = new vscode.EventEmitter<TechnicalDebtItem | undefined | null | void>();
    readonly onDidChangeTreeData: vscode.Event<TechnicalDebtItem | undefined | null | void> = this._onDidChangeTreeData.event;

    private debtData: TechnicalDebtReport | null = null;

    constructor(private refactoringService: RefactoringService) {}

    refresh(): void {
        this._onDidChangeTreeData.fire();
    }

    updateData(data: TechnicalDebtReport): void {
        this.debtData = data;
        this.refresh();
    }

    getTreeItem(element: TechnicalDebtItem): vscode.TreeItem {
        return element;
    }

    getChildren(element?: TechnicalDebtItem): Thenable<TechnicalDebtItem[]> {
        if (!this.debtData) {
            return Promise.resolve([
                new TechnicalDebtItem(
                    'No data available',
                    vscode.TreeItemCollapsibleState.None,
                    'Run analysis first',
                    'Click "Analyze Workspace" to get technical debt data'
                )
            ]);
        }

        if (!element) {
            // Root level items
            const items: TechnicalDebtItem[] = [];

            // Summary item
            items.push(new TechnicalDebtItem(
                'Summary',
                vscode.TreeItemCollapsibleState.Expanded,
                `${this.debtData.total_debt_hours?.toFixed(1) || 0}h ($${this.debtData.total_debt_cost?.toFixed(0) || 0})`,
                `Total technical debt: ${this.debtData.total_debt_hours?.toFixed(1) || 0} hours ($${this.debtData.total_debt_cost?.toFixed(0) || 0})`
            ));

            // Categories
            if (this.debtData.debt_by_category) {
                items.push(new TechnicalDebtItem(
                    'By Category',
                    vscode.TreeItemCollapsibleState.Collapsed,
                    `${Object.keys(this.debtData.debt_by_category).length} categories`,
                    'Technical debt breakdown by category'
                ));
            }

            // Issues
            if (this.debtData.debt_items && this.debtData.debt_items.length > 0) {
                items.push(new TechnicalDebtItem(
                    'Issues',
                    vscode.TreeItemCollapsibleState.Collapsed,
                    `${this.debtData.debt_items.length} items`,
                    'Individual technical debt items'
                ));
            }

            // Recommendations
            if (this.debtData.recommendations && this.debtData.recommendations.length > 0) {
                items.push(new TechnicalDebtItem(
                    'Recommendations',
                    vscode.TreeItemCollapsibleState.Collapsed,
                    `${this.debtData.recommendations.length} items`,
                    'Recommended actions to reduce technical debt'
                ));
            }

            return Promise.resolve(items);
        }

        // Child items
        if (element.label === 'Summary') {
            return Promise.resolve([
                new TechnicalDebtItem(
                    'Total Hours',
                    vscode.TreeItemCollapsibleState.None,
                    `${this.debtData.total_debt_hours?.toFixed(1) || 0}h`,
                    'Estimated hours to fix all technical debt'
                ),
                new TechnicalDebtItem(
                    'Total Cost',
                    vscode.TreeItemCollapsibleState.None,
                    `$${this.debtData.total_debt_cost?.toFixed(0) || 0}`,
                    'Estimated cost to fix all technical debt'
                )
            ]);
        }

        if (element.label === 'By Category' && this.debtData.debt_by_category) {
            const items = Object.entries(this.debtData.debt_by_category).map(([category, hours]) => {
                const item = new TechnicalDebtItem(
                    category.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
                    vscode.TreeItemCollapsibleState.None,
                    `${hours.toFixed(1)}h`,
                    `${category}: ${hours.toFixed(1)} hours`
                );
                
                // Set different icons for different categories
                if (category.includes('complexity')) {
                    item.iconPath = new vscode.ThemeIcon('graph');
                } else if (category.includes('duplicate')) {
                    item.iconPath = new vscode.ThemeIcon('copy');
                } else if (category.includes('naming')) {
                    item.iconPath = new vscode.ThemeIcon('symbol-variable');
                } else {
                    item.iconPath = new vscode.ThemeIcon('warning');
                }
                
                return item;
            });
            return Promise.resolve(items);
        }

        if (element.label === 'Issues' && this.debtData.debt_items) {
            const items = this.debtData.debt_items.slice(0, 20).map((item: any) => {
                const treeItem = new TechnicalDebtItem(
                    item.title || 'Unnamed Issue',
                    vscode.TreeItemCollapsibleState.None,
                    `${item.estimated_cost?.toFixed(1) || 0}h`,
                    item.description || 'No description available',
                    {
                        command: 'vscode.open',
                        title: 'Open File',
                        arguments: [vscode.Uri.file(item.file_path), { selection: new vscode.Range(item.line_start || 0, 0, item.line_end || 0, 0) }]
                    }
                );

                // Set icon based on severity
                if (item.severity === 'critical') {
                    treeItem.iconPath = new vscode.ThemeIcon('error');
                } else if (item.severity === 'high') {
                    treeItem.iconPath = new vscode.ThemeIcon('warning');
                } else {
                    treeItem.iconPath = new vscode.ThemeIcon('info');
                }

                return treeItem;
            });
            return Promise.resolve(items);
        }

        if (element.label === 'Recommendations' && this.debtData.recommendations) {
            const items = this.debtData.recommendations.map((recommendation: string, index: number) => {
                const item = new TechnicalDebtItem(
                    `Recommendation ${index + 1}`,
                    vscode.TreeItemCollapsibleState.None,
                    recommendation.substring(0, 50) + (recommendation.length > 50 ? '...' : ''),
                    recommendation
                );
                item.iconPath = new vscode.ThemeIcon('lightbulb');
                return item;
            });
            return Promise.resolve(items);
        }

        return Promise.resolve([]);
    }
}
