import * as vscode from 'vscode';
import { RefactoringService } from '../services/refactoringService';

export class RefactoringHoverProvider implements vscode.HoverProvider {
    constructor(private refactoringService: RefactoringService) {}

    async provideHover(
        document: vscode.TextDocument,
        position: vscode.Position,
        token: vscode.CancellationToken
    ): Promise<vscode.Hover | undefined> {
        // Only provide hovers for supported files
        if (!this.refactoringService.isFileSupported(document.fileName)) {
            return undefined;
        }

        // Get the word at the position
        const wordRange = document.getWordRangeAtPosition(position);
        if (!wordRange) {
            return undefined;
        }

        const word = document.getText(wordRange);
        const line = document.lineAt(position.line);
        const lineText = line.text;

        // Provide hover information for common code smells and patterns
        const hoverInfo = this.getHoverInfo(word, lineText, document.languageId);
        
        if (hoverInfo) {
            const markdown = new vscode.MarkdownString();
            markdown.isTrusted = true;
            markdown.supportHtml = true;
            
            markdown.appendMarkdown(`### 🔍 Code Analysis\n\n`);
            markdown.appendMarkdown(hoverInfo.description);
            
            if (hoverInfo.suggestions.length > 0) {
                markdown.appendMarkdown(`\n\n### 💡 Suggestions\n\n`);
                hoverInfo.suggestions.forEach(suggestion => {
                    markdown.appendMarkdown(`- ${suggestion}\n`);
                });
            }

            if (hoverInfo.commands.length > 0) {
                markdown.appendMarkdown(`\n\n### ⚡ Quick Actions\n\n`);
                hoverInfo.commands.forEach(cmd => {
                    markdown.appendMarkdown(`[${cmd.title}](command:${cmd.command})\n\n`);
                });
            }

            return new vscode.Hover(markdown, wordRange);
        }

        return undefined;
    }

    private getHoverInfo(word: string, lineText: string, languageId: string): {
        description: string;
        suggestions: string[];
        commands: Array<{title: string, command: string}>;
    } | undefined {
        
        // Detect code smells and provide information
        
        // Magic numbers
        if (/^\d+$/.test(word) && parseInt(word) > 1 && parseInt(word) !== 0) {
            return {
                description: `**Magic Number Detected**: The number \`${word}\` appears to be a magic number. Consider extracting it into a named constant for better readability and maintainability.`,
                suggestions: [
                    'Extract this number into a named constant',
                    'Add a comment explaining what this number represents',
                    'Consider if this should be configurable'
                ],
                commands: [
                    { title: 'Extract Variable', command: 'intelligentRefactoring.suggestRefactoring' }
                ]
            };
        }

        // Long method names (potential code smell)
        if (word.length > 30 && /^[a-zA-Z_][a-zA-Z0-9_]*$/.test(word)) {
            return {
                description: `**Long Identifier**: The identifier \`${word}\` is quite long (${word.length} characters). Consider if it can be simplified while maintaining clarity.`,
                suggestions: [
                    'Consider shortening the name while keeping it descriptive',
                    'Check if the function/variable has too many responsibilities',
                    'Use abbreviations for commonly understood terms'
                ],
                commands: [
                    { title: 'Get Refactoring Suggestions', command: 'intelligentRefactoring.suggestRefactoring' }
                ]
            };
        }

        // Detect complex conditionals
        if (lineText.includes('&&') || lineText.includes('||')) {
            const conditionCount = (lineText.match(/&&|\|\|/g) || []).length;
            if (conditionCount > 2) {
                return {
                    description: `**Complex Conditional**: This line contains ${conditionCount + 1} conditions. Complex conditionals can be hard to understand and test.`,
                    suggestions: [
                        'Consider extracting conditions into well-named boolean variables',
                        'Break down into multiple if statements',
                        'Use early returns to reduce nesting'
                    ],
                    commands: [
                        { title: 'Simplify Conditional', command: 'intelligentRefactoring.suggestRefactoring' }
                    ]
                };
            }
        }

        // Detect nested loops (performance concern)
        if (languageId === 'python' && lineText.trim().startsWith('for ') && lineText.includes(' in ')) {
            // Check if this might be a nested loop by looking for indentation
            const indentation = lineText.match(/^(\s*)/)?.[1]?.length || 0;
            if (indentation > 4) {
                return {
                    description: `**Potential Nested Loop**: This appears to be a nested loop. Nested loops can have performance implications, especially with large datasets.`,
                    suggestions: [
                        'Consider if the nested loop can be optimized',
                        'Look for opportunities to use list comprehensions (Python)',
                        'Consider using more efficient algorithms or data structures',
                        'Profile the code if performance is critical'
                    ],
                    commands: [
                        { title: 'Analyze Performance', command: 'intelligentRefactoring.analyzeFile' }
                    ]
                };
            }
        }

        // Detect TODO/FIXME comments
        if (lineText.includes('TODO') || lineText.includes('FIXME') || lineText.includes('HACK')) {
            const commentType = lineText.includes('TODO') ? 'TODO' : 
                              lineText.includes('FIXME') ? 'FIXME' : 'HACK';
            return {
                description: `**${commentType} Comment**: This line contains a ${commentType} comment, indicating technical debt or unfinished work.`,
                suggestions: [
                    'Consider prioritizing this item in your backlog',
                    'Add more details about what needs to be done',
                    'Create a ticket or issue to track this work',
                    'Estimate the effort required to address this'
                ],
                commands: [
                    { title: 'Show Technical Debt', command: 'intelligentRefactoring.showTechnicalDebt' }
                ]
            };
        }

        // Detect long parameter lists
        if (languageId === 'python' && lineText.includes('def ') && word === 'def') {
            const paramMatch = lineText.match(/def\s+\w+\s*\(([^)]*)\)/);
            if (paramMatch) {
                const params = paramMatch[1].split(',').filter(p => p.trim().length > 0);
                if (params.length > 4) {
                    return {
                        description: `**Long Parameter List**: This function has ${params.length} parameters. Functions with many parameters can be hard to use and understand.`,
                        suggestions: [
                            'Consider grouping related parameters into a data class or dictionary',
                            'Use keyword arguments with default values',
                            'Check if the function has too many responsibilities',
                            'Consider the builder pattern for complex object creation'
                        ],
                        commands: [
                            { title: 'Extract Parameter Object', command: 'intelligentRefactoring.suggestRefactoring' }
                        ]
                    };
                }
            }
        }

        return undefined;
    }
}
