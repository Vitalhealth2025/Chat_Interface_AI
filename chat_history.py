"""
Chat history management and conversation context tracking.
"""

from typing import List, Dict, Optional
from datetime import datetime
from config import MAX_HISTORY_MESSAGES, CONTEXT_WINDOW_LIMIT
from utils import calculate_token_estimate


class ChatHistory:
    """
    Manages chat history with token tracking and efficient context windows.
    """
    
    def __init__(self, max_messages: int = MAX_HISTORY_MESSAGES, 
                 context_limit: int = CONTEXT_WINDOW_LIMIT):
        self.messages: List[Dict] = []
        self.max_messages = max_messages
        self.context_limit = context_limit
        self.token_usage = {'input': 0, 'output': 0}
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None) -> Dict:
        """
        Add a message to the history.
        
        Args:
            role: 'user', 'assistant', or 'system'
            content: Message content
            metadata: Optional metadata (e.g., document references, function calls)
            
        Returns:
            Message object
        """
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'tokens': calculate_token_estimate(content),
            'metadata': metadata or {}
        }
        
        self.messages.append(message)
        
        # Keep only recent messages to stay within limit
        self._prune_history()
        
        return message
    
    def _prune_history(self):
        """
        Remove oldest messages if exceeding max_messages or token limit.
        Keeps the most recent messages.
        """
        # First prune by message count
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
        
        # Then prune by token count (keep most recent)
        total_tokens = sum(msg['tokens'] for msg in self.messages)
        
        while total_tokens > self.context_limit and len(self.messages) > 1:
            removed_msg = self.messages.pop(0)
            total_tokens -= removed_msg['tokens']
    
    def get_conversation_context(self, include_system: bool = True) -> List[Dict]:
        """
        Get formatted messages for API call.
        
        Args:
            include_system: Whether to include system message
            
        Returns:
            List of message dictionaries formatted for OpenAI API
        """
        context = []
        
        for msg in self.messages:
            formatted_msg = {
                'role': msg['role'],
                'content': msg['content']
            }
            context.append(formatted_msg)
        
        return context
    
    def get_recent_context(self, num_messages: int = 5) -> str:
        """
        Get a text summary of recent conversation.
        
        Args:
            num_messages: Number of recent messages to include
            
        Returns:
            Formatted text summary
        """
        recent = self.messages[-num_messages:]
        summary = "Recent conversation:\n"
        
        for msg in recent:
            role = msg['role'].upper()
            content = msg['content']
            if len(content) > 150:
                content = content[:150] + "..."
            summary += f"[{role}] {content}\n"
        
        return summary
    
    def update_token_usage(self, input_tokens: int, output_tokens: int):
        """
        Track API token usage.
        
        Args:
            input_tokens: Tokens used in request
            output_tokens: Tokens used in response
        """
        self.token_usage['input'] += input_tokens
        self.token_usage['output'] += output_tokens
    
    def get_statistics(self) -> Dict:
        """
        Get conversation statistics.
        
        Returns:
            Statistics dictionary
        """
        total_tokens = sum(msg['tokens'] for msg in self.messages)
        user_messages = sum(1 for msg in self.messages if msg['role'] == 'user')
        assistant_messages = sum(1 for msg in self.messages if msg['role'] == 'assistant')
        
        return {
            'total_messages': len(self.messages),
            'user_messages': user_messages,
            'assistant_messages': assistant_messages,
            'total_tokens_in_history': total_tokens,
            'api_input_tokens': self.token_usage['input'],
            'api_output_tokens': self.token_usage['output'],
            'api_total_tokens': self.token_usage['input'] + self.token_usage['output']
        }
    
    def clear(self):
        """Clear all history."""
        self.messages = []
        self.token_usage = {'input': 0, 'output': 0}
    
    def export_conversation(self) -> str:
        """
        Export conversation as formatted text.
        
        Returns:
            Formatted conversation text
        """
        export = "CONVERSATION EXPORT\n"
        export += "=" * 50 + "\n\n"
        
        for msg in self.messages:
            role = msg['role'].upper()
            timestamp = msg['timestamp']
            content = msg['content']
            tokens = msg['tokens']
            
            export += f"[{timestamp}] {role} (~{tokens} tokens)\n"
            export += f"{content}\n"
            export += "-" * 50 + "\n\n"
        
        stats = self.get_statistics()
        export += f"\nSTATISTICS:\n"
        export += f"Total Messages: {stats['total_messages']}\n"
        export += f"API Total Tokens: {stats['api_total_tokens']}\n"
        
        return export
