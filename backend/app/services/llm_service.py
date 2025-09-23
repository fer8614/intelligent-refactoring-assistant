"""
LLM Service for the Intelligent Refactoring Assistant
Handles communication with various LLM providers (OpenAI, Anthropic)
"""

import asyncio
import os
import time
from typing import Optional, Dict, Any, List
import logging
from abc import ABC, abstractmethod

try:
    import openai
except ImportError:
    openai = None

try:
    import anthropic
except ImportError:
    anthropic = None

from ..core.config import settings
from ..models.schemas import LLMResponse, RefactoringSuggestion, RefactoringType, Priority

logger = logging.getLogger(__name__)


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    async def generate_response(self, prompt: str, **kwargs) -> str:
        pass
    
    @abstractmethod
    def get_model_name(self) -> str:
        pass


class OpenAIProvider(BaseLLMProvider):
    """OpenAI GPT provider"""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        if not openai:
            raise ImportError("OpenAI library not installed. Run: pip install openai")
        
        self.client = openai.AsyncOpenAI(api_key=api_key)
        self.model = model
    
    async def generate_response(self, prompt: str, **kwargs) -> str:
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=kwargs.get("max_tokens", settings.MAX_TOKENS),
                temperature=kwargs.get("temperature", settings.TEMPERATURE)
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    def get_model_name(self) -> str:
        return self.model


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude provider"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        if not anthropic:
            raise ImportError("Anthropic library not installed. Run: pip install anthropic")
        
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.model = model
    
    async def generate_response(self, prompt: str, **kwargs) -> str:
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=kwargs.get("max_tokens", settings.MAX_TOKENS),
                temperature=kwargs.get("temperature", settings.TEMPERATURE),
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise
    
    def get_model_name(self) -> str:
        return self.model


class LLMService:
    """Main LLM service that handles different providers"""
    
    def __init__(self):
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the LLM provider based on configuration"""
        provider = settings.DEFAULT_LLM_PROVIDER.lower()

        if provider == 'mock':
            # Mock provider for testing without API keys
            return None

        elif provider == 'openai':
            api_key = settings.OPENAI_API_KEY
            if not api_key:
                logger.warning("OpenAI API key not configured, using mock responses")
                return None
            return OpenAIProvider(api_key=api_key)

        elif provider == 'anthropic':
            api_key = settings.ANTHROPIC_API_KEY
            if not api_key:
                logger.warning("Anthropic API key not configured, using mock responses")
                return None
            return AnthropicProvider(api_key=api_key)

        else:
            logger.warning(f"Unsupported LLM provider: {provider}, using mock responses")
            return None
    
    async def generate_response(self, prompt: str, **kwargs) -> LLMResponse:
        """Generate a response using the configured LLM provider"""
        start_time = time.time()
        
        try:
            if self.provider is None:
                # Mock response for testing
                content = self._generate_mock_response(prompt)
                processing_time = time.time() - start_time
                
                return LLMResponse(
                    content=content,
                    model_used="mock-model",
                    tokens_used=0,
                    confidence=0.8,
                    processing_time=processing_time,
                    success=True
                )
            
            content = await self.provider.generate_response(prompt, **kwargs)
            processing_time = time.time() - start_time
            
            return LLMResponse(
                content=content,
                model_used=self.provider.get_model_name(),
                tokens_used=0,
                confidence=0.9,
                processing_time=processing_time,
                success=True
            )
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"LLM generation failed: {e}")
            
            return LLMResponse(
                content=f"Error generating response: {str(e)}",
                model_used=self.provider.get_model_name() if self.provider else "unknown",
                tokens_used=0,
                confidence=0.0,
                processing_time=processing_time,
                success=False,
                error=str(e)
            )
    
    async def analyze_code_for_refactoring(
        self, 
        code_content: str, 
        file_path: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> List[RefactoringSuggestion]:
        """Analyze code and generate refactoring suggestions"""
        
        prompt = self._build_refactoring_prompt(code_content, file_path, context)
        
        try:
            response = await self.generate_response(prompt)
            suggestions = self._parse_refactoring_response(response.content, file_path)
            return suggestions
        
        except Exception as e:
            logger.error(f"Code analysis failed: {e}")
            return []
    
    def _build_refactoring_prompt(
        self, 
        code_content: str, 
        file_path: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Build a prompt for refactoring analysis"""
        
        context_info = ""
        if context:
            context_info = f"\nAdditional Context:\n{context}"
        
        prompt = f"""
You are an expert software engineer specializing in code refactoring and technical debt reduction. 
Analyze the following code and provide specific, actionable refactoring suggestions.

File: {file_path}
Code:
```
{code_content}
```
{context_info}

Please provide refactoring suggestions in the following JSON format:
{{
    "suggestions": [
        {{
            "type": "extract_method|rename_variable|remove_duplication|simplify_conditional|extract_class|move_method|inline_method|replace_magic_number",
            "title": "Brief title of the suggestion",
            "description": "Detailed description of what needs to be refactored",
            "line_start": 1,
            "line_end": 10,
            "original_code": "Code that needs refactoring",
            "suggested_code": "Improved code after refactoring",
            "explanation": "Why this refactoring improves the code",
            "confidence": 0.9,
            "estimated_impact": "High|Medium|Low impact description",
            "estimated_effort": "Time estimate (e.g., '30 minutes', '2 hours')",
            "priority": "critical|high|medium|low"
        }}
    ]
}}

Focus on:
1. Code smells and anti-patterns
2. Complexity reduction opportunities
3. Readability improvements
4. Performance optimizations
5. Security vulnerabilities
6. Maintainability enhancements

Provide practical, implementable suggestions with clear before/after code examples.
"""
        return prompt
    
    def _parse_refactoring_response(self, response_content: str, file_path: str) -> List[RefactoringSuggestion]:
        """Parse LLM response into RefactoringSuggestion objects"""
        import json
        import uuid
        
        try:
            # Try to extract JSON from the response
            start_idx = response_content.find('{')
            end_idx = response_content.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                logger.warning("No JSON found in LLM response")
                return []
            
            json_str = response_content[start_idx:end_idx]
            data = json.loads(json_str)
            
            suggestions = []
            for suggestion_data in data.get("suggestions", []):
                try:
                    suggestion = RefactoringSuggestion(
                        id=str(uuid.uuid4()),
                        type=RefactoringType(suggestion_data.get("type", "extract_method")),
                        title=suggestion_data.get("title", ""),
                        description=suggestion_data.get("description", ""),
                        file_path=file_path,
                        line_start=suggestion_data.get("line_start", 1),
                        line_end=suggestion_data.get("line_end", 1),
                        original_code=suggestion_data.get("original_code", ""),
                        suggested_code=suggestion_data.get("suggested_code", ""),
                        explanation=suggestion_data.get("explanation", ""),
                        confidence=suggestion_data.get("confidence", 0.5),
                        estimated_impact=suggestion_data.get("estimated_impact", "Medium"),
                        estimated_effort=suggestion_data.get("estimated_effort", "Unknown"),
                        priority=Priority(suggestion_data.get("priority", "medium"))
                    )
                    suggestions.append(suggestion)
                
                except Exception as e:
                    logger.warning(f"Failed to parse suggestion: {e}")
                    continue
            
            return suggestions
        
        except Exception as e:
            logger.error(f"Failed to parse refactoring response: {e}")
            return []
    
    async def explain_technical_debt(self, code_content: str, issues: List[str]) -> str:
        """Generate explanation of technical debt in business terms"""
        
        issues_text = "\n".join([f"- {issue}" for issue in issues])
        
        prompt = f"""
You are a technical consultant explaining code quality issues to business stakeholders.
Translate the following technical debt into business impact and ROI terms.

Code Issues Found:
{issues_text}

Code Sample:
```
{code_content[:1000]}...
```

Please provide:
1. Business impact of these issues (cost, risk, productivity)
2. Estimated cost of not fixing (technical debt interest)
3. ROI calculation for fixing these issues
4. Timeline recommendations
5. Risk assessment

Use clear, non-technical language that executives can understand.
Focus on measurable business outcomes.
"""
        
        try:
            response = await self.generate_response(prompt)
            return response.content
        except Exception as e:
            logger.error(f"Technical debt explanation failed: {e}")
            return "Unable to generate business impact analysis."
    
    async def generate_commit_message(self, changes: str, refactoring_type: str) -> str:
        """Generate a meaningful commit message for refactoring changes"""
        
        prompt = f"""
Generate a concise, meaningful Git commit message for the following refactoring changes:

Refactoring Type: {refactoring_type}
Changes Made:
{changes}

Follow conventional commit format:
- Use imperative mood
- Start with a verb (refactor, extract, rename, etc.)
- Be specific but concise
- Maximum 50 characters for the subject line

Example formats:
- "refactor: extract user validation logic into separate method"
- "rename: clarify variable names in payment processing"
- "remove: eliminate duplicate code in data handlers"

Provide only the commit message, no additional text.
"""
        
        try:
            response = await self.generate_response(prompt, max_tokens=100)
            return response.content.strip().strip('"').strip("'")
        except Exception as e:
            logger.error(f"Commit message generation failed: {e}")
            return f"refactor: {refactoring_type} improvements"
    
    def _generate_mock_response(self, prompt: str) -> str:
        """Generate mock responses for testing without API keys"""
        
        if "refactoring" in prompt.lower():
            return """
            # Refactored Code (Mock Response)
            
            def calculate_total(items):
                \"\"\"Calculate the total price of items\"\"\"
                if not items:
                    return 0.0
                
                return sum(item.price for item in items if item.price > 0)
            
            # Improvements made:
            # 1. Added input validation
            # 2. Added docstring
            # 3. Used list comprehension for better performance
            # 4. Added type safety check
            """
        
        elif "business impact" in prompt.lower():
            return """
            ## Business Impact Analysis (Mock Response)
            
            **Cost of Technical Debt:** $15,000 - $25,000 annually
            
            **Key Risks:**
            - 30% slower development velocity
            - Increased bug rate and customer complaints
            - Developer productivity loss
            
            **ROI of Fixing:**
            - Investment: 40-60 hours ($3,000 - $4,500)
            - Annual savings: $15,000+
            - Payback period: 3-4 months
            
            **Recommendation:** Prioritize refactoring within next sprint
            """
        
        elif "commit message" in prompt.lower():
            return "refactor: extract method and improve code readability"
        
        else:
            return """
            This is a mock response for testing purposes. 
            To get real AI-powered suggestions, please configure your OpenAI or Anthropic API key 
            in the .env file and set DEFAULT_LLM_PROVIDER accordingly.
            
            Mock analysis suggests:
            - Code structure looks good
            - Consider adding more documentation
            - Some functions could be simplified
            """
