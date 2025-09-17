import * as vscode from 'vscode';
import { RefactoringService } from '../services/refactoringService';

export class RefactoringCodeActionProvider implements vscode.CodeActionProvider {
    constructor(private refactoringService: RefactoringService) {}

    async provideCodeActions(
        document: vscode.TextDocument,
        range: vscode.Range | vscode.Selection,
        context: vscode.CodeActionContext,
        token: vscode.CancellationToken
    ): Promise<vscode.CodeAction[]> {
        const actions: vscode.CodeAction[] = [];

        // Only provide actions for supported files
        if (!this.refactoringService.isFileSupported(document.fileName)) {
            return actions;
        }

        // Don't provide actions if file should be excluded
        if (this.refactoringService.shouldExcludeFile(document.fileName)) {
            return actions;
        }

        // Get selected text
        const selectedText = document.getText(range);
        
        // Only provide actions if there's selected text or if there are diagnostics
        if (!selectedText && context.diagnostics.length === 0) {
            return actions;
        }

        try {
            // Quick actions that don't require backend call
            actions.push(...this.getQuickActions(document, range, selectedText));

            // If there's selected text, offer to get AI suggestions
            if (selectedText && selectedText.trim().length > 10) {
                const aiSuggestionsAction = new vscode.CodeAction(
                    'Get AI Refactoring Suggestions',
                    vscode.CodeActionKind.Refactor
                );
                aiSuggestionsAction.command = {
                    command: 'intelligentRefactoring.suggestRefactoring',
                    title: 'Get AI Refactoring Suggestions'
                };
                aiSuggestionsAction.isPreferred = true;
                actions.push(aiSuggestionsAction);
            }

            // Analyze current file action
            const analyzeFileAction = new vscode.CodeAction(
                'Analyze Current File',
                vscode.CodeActionKind.Source
            );
            analyzeFileAction.command = {
                command: 'intelligentRefactoring.analyzeFile',
                title: 'Analyze Current File'
            };
            actions.push(analyzeFileAction);

        } catch (error) {
            console.error('Error providing code actions:', error);
        }

        return actions;
    }

    private getQuickActions(
        document: vscode.TextDocument,
        range: vscode.Range,
        selectedText: string
    ): vscode.CodeAction[] {
        const actions: vscode.CodeAction[] = [];
        const language = document.languageId;

        if (!selectedText || selectedText.trim().length < 5) {
            return actions;
        }

        // Extract Method suggestion
        if (this.shouldSuggestExtractMethod(selectedText, language)) {
            const extractMethodAction = new vscode.CodeAction(
                'Extract Method',
                vscode.CodeActionKind.RefactorExtract
            );
            extractMethodAction.edit = this.createExtractMethodEdit(document, range, selectedText, language);
            extractMethodAction.isPreferred = false;
            actions.push(extractMethodAction);
        }

        // Extract Variable suggestion
        if (this.shouldSuggestExtractVariable(selectedText, language)) {
            const extractVariableAction = new vscode.CodeAction(
                'Extract Variable',
                vscode.CodeActionKind.RefactorExtract
            );
            extractVariableAction.edit = this.createExtractVariableEdit(document, range, selectedText, language);
            actions.push(extractVariableAction);
        }

        // Simplify conditional suggestion
        if (this.shouldSuggestSimplifyConditional(selectedText, language)) {
            const simplifyAction = new vscode.CodeAction(
                'Simplify Conditional',
                vscode.CodeActionKind.RefactorRewrite
            );
            simplifyAction.command = {
                command: 'intelligentRefactoring.suggestRefactoring',
                title: 'Get Suggestions for Simplifying Conditional'
            };
            actions.push(simplifyAction);
        }

        return actions;
    }

    private shouldSuggestExtractMethod(text: string, language: string): boolean {
        const lines = text.split('\n').filter(line => line.trim().length > 0);
        
        // Suggest extract method if:
        // - More than 5 lines of code
        // - Contains control structures (if, for, while)
        // - Not already a single method call
        
        if (lines.length < 5) return false;
        
        const hasControlStructures = /\b(if|for|while|switch|try)\b/.test(text);
        const isComplexLogic = text.includes('&&') || text.includes('||') || text.includes('?');
        
        return hasControlStructures || isComplexLogic;
    }

    private shouldSuggestExtractVariable(text: string, language: string): boolean {
        // Suggest extract variable if:
        // - Single expression that's complex
        // - Repeated calculations
        // - Magic numbers or strings
        
        const lines = text.split('\n');
        if (lines.length > 3) return false; // Too many lines for variable extraction
        
        const hasComplexExpression = /[+\-*/()]{3,}/.test(text) || /\.\w+\(\)/.test(text);
        const hasMagicNumbers = /\b\d{2,}\b/.test(text);
        
        return hasComplexExpression || hasMagicNumbers;
    }

    private shouldSuggestSimplifyConditional(text: string, language: string): boolean {
        // Suggest simplify conditional if:
        // - Nested if statements
        // - Complex boolean expressions
        // - Multiple conditions
        
        const nestedIfs = (text.match(/\bif\b/g) || []).length > 1;
        const complexBoolean = (text.match(/&&|\|\|/g) || []).length > 2;
        const hasElseIf = /else\s+if/.test(text);
        
        return nestedIfs || complexBoolean || hasElseIf;
    }

    private createExtractMethodEdit(
        document: vscode.TextDocument,
        range: vscode.Range,
        selectedText: string,
        language: string
    ): vscode.WorkspaceEdit {
        const edit = new vscode.WorkspaceEdit();
        
        // Simple extract method implementation
        const methodName = 'extractedMethod';
        const indentation = this.getIndentation(document, range.start.line);
        
        let methodDeclaration: string;
        let methodCall: string;
        
        switch (language) {
            case 'python':
                methodDeclaration = `${indentation}def ${methodName}(self):\n${this.indentText(selectedText, indentation + '    ')}\n\n`;
                methodCall = `${indentation}self.${methodName}()`;
                break;
            case 'javascript':
            case 'typescript':
                methodDeclaration = `${indentation}${methodName}() {\n${this.indentText(selectedText, indentation + '    ')}\n${indentation}}\n\n`;
                methodCall = `${indentation}this.${methodName}();`;
                break;
            case 'java':
                methodDeclaration = `${indentation}private void ${methodName}() {\n${this.indentText(selectedText, indentation + '    ')}\n${indentation}}\n\n`;
                methodCall = `${indentation}${methodName}();`;
                break;
            default:
                return edit; // Unsupported language
        }
        
        // Replace selected text with method call
        edit.replace(document.uri, range, methodCall);
        
        // Insert method declaration before the current method/class
        const insertPosition = this.findInsertPosition(document, range.start.line);
        edit.insert(document.uri, insertPosition, methodDeclaration);
        
        return edit;
    }

    private createExtractVariableEdit(
        document: vscode.TextDocument,
        range: vscode.Range,
        selectedText: string,
        language: string
    ): vscode.WorkspaceEdit {
        const edit = new vscode.WorkspaceEdit();
        
        const variableName = 'extractedValue';
        const indentation = this.getIndentation(document, range.start.line);
        
        let variableDeclaration: string;
        
        switch (language) {
            case 'python':
                variableDeclaration = `${indentation}${variableName} = ${selectedText.trim()}\n`;
                break;
            case 'javascript':
            case 'typescript':
                variableDeclaration = `${indentation}const ${variableName} = ${selectedText.trim()};\n`;
                break;
            case 'java':
                variableDeclaration = `${indentation}var ${variableName} = ${selectedText.trim()};\n`;
                break;
            default:
                return edit;
        }
        
        // Insert variable declaration before the current line
        const lineStart = new vscode.Position(range.start.line, 0);
        edit.insert(document.uri, lineStart, variableDeclaration);
        
        // Replace selected text with variable name
        edit.replace(document.uri, range, variableName);
        
        return edit;
    }

    private getIndentation(document: vscode.TextDocument, lineNumber: number): string {
        const line = document.lineAt(lineNumber);
        const match = line.text.match(/^(\s*)/);
        return match ? match[1] : '';
    }

    private indentText(text: string, indentation: string): string {
        return text.split('\n').map(line => 
            line.trim() ? indentation + line : line
        ).join('\n');
    }

    private findInsertPosition(document: vscode.TextDocument, currentLine: number): vscode.Position {
        // Simple implementation: insert at the beginning of the current function/class
        // In a real implementation, you'd parse the AST to find the right position
        
        for (let i = currentLine; i >= 0; i--) {
            const line = document.lineAt(i).text;
            if (/^\s*(def|function|class|public|private)\s/.test(line)) {
                return new vscode.Position(i, 0);
            }
        }
        
        // Fallback: insert at the beginning of the file
        return new vscode.Position(0, 0);
    }
}
