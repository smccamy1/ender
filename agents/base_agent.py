"""
Base Agent Class - Foundation for all AI agents in the simulator
"""

from typing import Dict, Any, Optional
from abc import ABC, abstractmethod
import os
import json
from openai import OpenAI
from anthropic import Anthropic


class BaseAgent(ABC):
    """
    Abstract base class for all AI agents in the Organization Simulator.
    
    All agents (OrgStructureAgent, TechStackAgent, DomainAgent, etc.) inherit from this
    and implement the generate() method and get_system_prompt() method.
    """
    
    def __init__(self, model: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize the agent with AI model configuration
        
        Args:
            model: AI model to use (e.g., 'gpt-4', 'claude-3-sonnet-20240229')
            api_key: API key for the AI provider (optional, reads from env if not provided)
        """
        self.model = model or os.getenv('DEFAULT_AI_MODEL', 'gpt-4')
        self.api_key = api_key
        
        # Initialize appropriate client based on model
        if self.model.startswith('gpt'):
            self.client = OpenAI(api_key=api_key or os.getenv('OPENAI_API_KEY'))
            self.provider = 'openai'
        elif self.model.startswith('claude'):
            self.client = Anthropic(api_key=api_key or os.getenv('ANTHROPIC_API_KEY'))
            self.provider = 'anthropic'
        else:
            raise ValueError(f"Unsupported model: {self.model}")
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Return the system prompt that defines the agent's role and expertise.
        Must be implemented by each agent.
        """
        pass
    
    @abstractmethod
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main generation method - must be implemented by each agent.
        
        Args:
            context: Dictionary with all necessary context for generation
        
        Returns:
            Dictionary with generated content
        """
        pass
    
    def generate_structured_output(
        self,
        prompt: str,
        output_schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4000
    ) -> Dict[str, Any]:
        """
        Generate structured JSON output from the AI model
        
        Args:
            prompt: User prompt describing what to generate
            output_schema: Expected JSON schema for the output
            system_prompt: System prompt (uses get_system_prompt() if not provided)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
        
        Returns:
            Parsed JSON output matching the schema
        """
        system_msg = system_prompt or self.get_system_prompt()
        
        # Add schema to prompt
        full_prompt = f"""{prompt}

Output ONLY valid JSON matching this schema:
{json.dumps(output_schema, indent=2)}

Do not include any markdown formatting or code blocks, just the raw JSON."""
        
        if self.provider == 'openai':
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": full_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            content = response.choices[0].message.content
        
        elif self.provider == 'anthropic':
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_msg,
                messages=[
                    {"role": "user", "content": full_prompt}
                ]
            )
            content = response.content[0].text
        
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
        
        # Parse JSON from response
        try:
            # Remove markdown code blocks if present
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0]
            elif '```' in content:
                content = content.split('```')[1].split('```')[0]
            
            return json.loads(content.strip())
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON: {e}")
            print(f"Raw content: {content}")
            raise
    
    def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        Generate free-form text output
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (uses get_system_prompt() if not provided)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
        
        Returns:
            Generated text
        """
        system_msg = system_prompt or self.get_system_prompt()
        
        if self.provider == 'openai':
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        
        elif self.provider == 'anthropic':
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_msg,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text
        
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
    
    def validate_output(self, output: Dict[str, Any], required_keys: list) -> bool:
        """
        Validate that output contains required keys
        
        Args:
            output: Generated output dictionary
            required_keys: List of required keys
        
        Returns:
            True if all required keys present
        """
        return all(key in output for key in required_keys)
    
    def retry_generation(
        self,
        generation_func,
        max_retries: int = 3,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Retry generation with exponential backoff on failure
        
        Args:
            generation_func: Function to call for generation
            max_retries: Maximum number of retry attempts
            **kwargs: Arguments to pass to generation_func
        
        Returns:
            Generated output
        """
        import time
        
        for attempt in range(max_retries):
            try:
                result = generation_func(**kwargs)
                return result
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"Generation failed (attempt {attempt + 1}/{max_retries}), "
                      f"retrying in {wait_time}s: {e}")
                time.sleep(wait_time)
        
        raise RuntimeError("Max retries exceeded")
