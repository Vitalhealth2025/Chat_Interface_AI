"""
OpenAI API integration module with optimizations for efficiency.
"""

import os
from typing import Optional, List, Dict
from openai import OpenAI
from dotenv import load_dotenv
from config import DEFAULT_MODEL, TEMPERATURE, MAX_COMPLETION_TOKENS, DEFAULT_SYSTEM_PROMPT


class OpenAIChat:
    """
    Wrapper around OpenAI API with conversation management and efficiency tracking.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL,
                 system_prompt: str = DEFAULT_SYSTEM_PROMPT, temperature: float = TEMPERATURE):
        """
        Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key (uses env var if not provided)
            model: Model to use
            system_prompt: System prompt for the assistant
            temperature: Model temperature for response randomness
        """
        # Load from .env if available
        load_dotenv()
        
        # Use provided key or get from environment
        if api_key is None:
            api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            raise ValueError(
                "OpenAI API key not found. "
                "Please provide it as parameter or set OPENAI_API_KEY environment variable"
            )
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.system_prompt = system_prompt
        self.temperature = temperature
        self.total_tokens_used = 0
        self.call_count = 0
    
    def create_completion(self, messages: List[Dict], system_prompt: Optional[str] = None,
                         temperature: Optional[float] = None, max_tokens: Optional[int] = None) -> Dict:
        """
        Create a chat completion efficiently.
        
        Args:
            messages: List of message dictionaries
            system_prompt: Override default system prompt
            temperature: Override default temperature
            max_tokens: Override default max tokens
            
        Returns:
            Response dictionary with completion and token usage
        """
        # Use instance defaults if not provided
        system = system_prompt or self.system_prompt
        temp = temperature if temperature is not None else self.temperature
        max_tok = max_tokens or MAX_COMPLETION_TOKENS
        
        # Construct messages with system prompt
        formatted_messages = [
            {"role": "system", "content": system}
        ]
        formatted_messages.extend(messages)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temp,
                max_tokens=max_tok
            )
            
            # Extract data
            completion_text = response.choices[0].message.content
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            
            # Track usage
            self.total_tokens_used += total_tokens
            self.call_count += 1
            
            return {
                'success': True,
                'content': completion_text,
                'tokens': {
                    'input': input_tokens,
                    'output': output_tokens,
                    'total': total_tokens
                },
                'model': self.model
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'content': None
            }
    
    def create_completion_with_context(self, user_message: str, context: str = "",
                                      messages: Optional[List[Dict]] = None) -> Dict:
        """
        Create completion with document context for RAG.
        
        Args:
            user_message: The user's question
            context: Document context from RAG
            messages: Previous conversation messages
            
        Returns:
            Response dictionary
        """
        # Build message list
        msg_list = messages or []
        
        # Add current date to system prompt for correctness
        from datetime import datetime
        current_datetime = datetime.now()
        current_date = current_datetime.strftime('%Y-%m-%d %H:%M:%S')
        readable_date = current_datetime.strftime('%B %d, %Y at %I:%M %p')

        date_hint = f"Current date and time: {current_date} ({readable_date})"

        if context:
            enhanced_prompt = f"{self.system_prompt}\n\n{date_hint}\n\n{context}"
        else:
            enhanced_prompt = f"{self.system_prompt}\n\n{date_hint}"

        # Add current user message
        msg_list.append({"role": "user", "content": user_message})

        return self.create_completion(msg_list, system_prompt=enhanced_prompt)
    
    def stream_completion(self, messages: List[Dict], system_prompt: Optional[str] = None,
                         temperature: Optional[float] = None):
        """
        Stream a chat completion for real-time response.
        
        Args:
            messages: List of message dictionaries
            system_prompt: Override default system prompt
            temperature: Override default temperature
            
        Yields:
            Streamed response chunks
        """
        system = system_prompt or self.system_prompt
        temp = temperature if temperature is not None else self.temperature
        
        formatted_messages = [
            {"role": "system", "content": system}
        ]
        formatted_messages.extend(messages)
        
        try:
            with self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temp,
                stream=True
            ) as stream:
                for text in stream.text_stream:
                    yield text
                    
        except Exception as e:
            yield f"\n[Error: {str(e)}]"
    
    def get_model_info(self) -> Dict:
        """
        Get information about current model configuration.
        
        Returns:
            Model information dictionary
        """
        return {
            'model': self.model,
            'temperature': self.temperature,
            'max_tokens': MAX_COMPLETION_TOKENS,
            'total_tokens_used': self.total_tokens_used,
            'total_api_calls': self.call_count,
            'avg_tokens_per_call': self.total_tokens_used // max(self.call_count, 1)
        }
    
    def list_available_models(self) -> List[str]:
        """
        List commonly used models (doesn't require API call).
        
        Returns:
            List of model names
        """
        return [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
            "gpt-3.5-turbo",
            "gpt-4.1"
        ]
    
    def set_model(self, model: str):
        """
        Switch to a different model.
        
        Args:
            model: Model name to use
        """
        self.model = model
        print(f"Model switched to: {model}")
    
    def set_temperature(self, temperature: float):
        """
        Set response temperature.
        
        Args:
            temperature: Temperature value (0-2)
        """
        if 0 <= temperature <= 2:
            self.temperature = temperature
            print(f"Temperature set to: {temperature}")
        else:
            print("Temperature must be between 0 and 2")
    
    def reset_usage_tracking(self):
        """Reset token usage tracking."""
        self.total_tokens_used = 0
        self.call_count = 0
        print("Usage tracking reset")
