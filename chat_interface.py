"""
Main Chat Interface combining all components.
"""

import os
import re
import json
import requests
from typing import Optional, List, Tuple
from chat_history import ChatHistory
from rag_processor import RAGProcessor
from openai_integration import OpenAIChat
from config import DEFAULT_SYSTEM_PROMPT, BROWSE_TIMEOUT
from current_info_fetcher import current_info_fetcher


class AIChat:
    """
    Complete AI chat interface with history, RAG, and file support.
    """
    
    def __init__(self, api_key: Optional[str] = None, system_prompt: str = DEFAULT_SYSTEM_PROMPT,
                 enable_rag: bool = True):
        """
        Initialize the chat interface.
        
        Args:
            api_key: OpenAI API key
            system_prompt: System prompt for the AI
            enable_rag: Enable RAG pipeline for document retrieval
        """
        self.openai = OpenAIChat(api_key=api_key, system_prompt=system_prompt)
        self.history = ChatHistory()
        self.rag = RAGProcessor() if enable_rag else None
        self.enable_rag = enable_rag
        self.last_document_error: Optional[str] = None
    
    def load_document(self, file_path: str) -> Optional[dict]:
        """
        Load a document for RAG.
        
        Args:
            file_path: Path to document file
            
        Returns:
            Document metadata if successful, otherwise None
        """
        if not self.enable_rag:
            print("RAG is not enabled for this chat instance")
            self.last_document_error = "RAG is not enabled for this chat instance"
            return None
        
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            self.last_document_error = f"File not found: {file_path}"
            return None

        result = self.rag.add_document(file_path)
        self.last_document_error = None if result else getattr(self.rag, 'last_error', None)
        return result
    
    def chat(self, user_message: str, use_rag: bool = True) -> Tuple[str, dict]:
        """
        Send a message and get a response, optionally using RAG.
        
        Args:
            user_message: User's message
            use_rag: Use RAG pipeline if available
            
        Returns:
            Tuple of (response_text, metadata)
        """
        # Add user message to history
        self.history.add_message('user', user_message)
        
        # Check if current information is needed
        current_info_context = self._get_current_info_context(user_message)
        
        # Get RAG context if enabled
        rag_context = ""
        if use_rag and self.enable_rag and self.rag.documents:
            rag_context = self.rag.get_document_context(user_message)
        
        # Combine contexts
        combined_context = ""
        if current_info_context and rag_context:
            combined_context = f"{current_info_context}\n\n{rag_context}"
        elif current_info_context:
            combined_context = current_info_context
        elif rag_context:
            combined_context = rag_context
        
        # Get conversation history
        conversation = self.history.get_conversation_context()
        
        # Create completion
        response_dict = self.openai.create_completion_with_context(
            user_message=user_message,
            context=combined_context,
            messages=conversation
        )
        
        if response_dict['success']:
            response_text = response_dict['content']
            
            # Add assistant response to history
            metadata = {'rag_used': bool(rag_context), 'context_chars': len(rag_context)}
            self.history.add_message('assistant', response_text, metadata=metadata)
            
            # Update token tracking
            tokens = response_dict['tokens']
            self.history.update_token_usage(tokens['input'], tokens['output'])
            
            return response_text, {
                'success': True,
                'tokens': tokens,
                'rag_used': bool(rag_context),
                'documents_count': len(self.rag.documents) if self.rag else 0
            }
        else:
            error_msg = response_dict.get('error', 'Unknown error')
            return f"Error: {error_msg}", {'success': False, 'error': error_msg}
    
    def load_url(self, url: str) -> Optional[dict]:
        """
        Fetch a web page and load its extracted text into the RAG store.
        """
        if not self.enable_rag:
            print("RAG is not enabled for this chat instance")
            return None

        if not url.startswith(('http://', 'https://')):
            url = f'http://{url}'

        try:
            response = requests.get(url, timeout=BROWSE_TIMEOUT)
            response.raise_for_status()
        except Exception as e:
            print(f"✗ Failed to load URL {url}: {str(e)}")
            return None

        page_text = self._extract_text_from_html(response.text)
        if not page_text:
            print(f"✗ No readable content found at {url}")
            return None

        return self.rag.add_text_document(page_text, title=url)

    def browse_url(self, url: str) -> Tuple[str, dict]:
        """
        Fetch a website and return a quick summary of the browsed content.
        """
        result = self.load_url(url)
        if not result:
            return f"Error: Unable to browse URL {url}", {'success': False}

        snippet = result.get('full_text', '')[:2000]
        summary = (
            f"Browsed URL: {result.get('source')}\n"
            f"Document size: {result.get('token_count', 0)} tokens\n\n"
            f"{snippet}"
        )
        return summary, {'success': True, 'metadata': result}

    def chat_with_url(self, url: str, user_message: str, use_rag: bool = True) -> Tuple[str, dict]:
        """
        Browse a URL and then chat using the content as part of the response context.
        """
        load_result = self.load_url(url)
        if not load_result:
            return f"Error: Failed to browse and load URL {url}", {'success': False}
        return self.chat(user_message, use_rag=use_rag)

    def view_document(self, document_id: int) -> Optional[str]:
        """
        Return the extracted content of a loaded document by ID.
        """
        if not self.enable_rag or not self.rag:
            return None

        return self.rag.get_document_text(document_id)

    def _extract_text_from_html(self, html: str) -> str:
        """
        Extract readable text from raw HTML content.
        """
        # Remove scripts and styles
        cleaned = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', html, flags=re.S | re.I)
        cleaned = re.sub(r'<[^>]+>', ' ', cleaned)
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        return cleaned

    def _get_current_info_context(self, user_message: str) -> str:
        """
        Detect if current information is needed and fetch it.
        
        Args:
            user_message: User's message
            
        Returns:
            Context string with current information or empty string
        """
        message_lower = user_message.lower()
        
        # Keywords that indicate current information is needed
        current_keywords = {
            'current': ['current', 'now', 'today', 'latest', 'recent', 'upcoming'],
            'time_date': ['time', 'date', 'datetime', 'day', 'month', 'year', 'today'],
            'weather': ['weather', 'forecast', 'temperature'],
            'news': ['news', 'headlines', 'breaking'],
            'stock': ['stock', 'price', 'market', 'trading'],
            'events': ['events', 'calendar', 'schedule', 'meeting'],
            'trends': ['trends', 'popular', 'hot', 'trending']
        }
        
        context_parts = []
        
        # Always include current time/date for time-related queries
        if any(keyword in message_lower for keyword in current_keywords['time_date']):
            time_info = current_info_fetcher.get_current_time_info()
            context_parts.append(f"📅 CURRENT TIME INFO: {json.dumps(time_info, indent=2)}")
        
        # Check for other current information needs
        if any(keyword in message_lower for keyword in current_keywords['weather']):
            weather_info = current_info_fetcher.get_current_weather()
            context_parts.append(f"🌤️ CURRENT WEATHER: {json.dumps(weather_info, indent=2)}")
        
        if any(keyword in message_lower for keyword in current_keywords['news']):
            news_info = current_info_fetcher.get_current_news_headlines()
            context_parts.append(f"📰 CURRENT NEWS: {json.dumps(news_info, indent=2)}")
        
        if any(keyword in message_lower for keyword in current_keywords['stock']):
            stock_info = current_info_fetcher.get_current_stock_price()
            context_parts.append(f"📈 CURRENT STOCK INFO: {json.dumps(stock_info, indent=2)}")
        
        if any(keyword in message_lower for keyword in current_keywords['events']):
            events_info = current_info_fetcher.get_upcoming_events()
            context_parts.append(f"📅 UPCOMING EVENTS: {json.dumps(events_info, indent=2)}")
        
        if any(keyword in message_lower for keyword in current_keywords['trends']):
            trends_info = current_info_fetcher.get_current_trends()
            context_parts.append(f"🔥 CURRENT TRENDS: {json.dumps(trends_info, indent=2)}")
        
        if context_parts:
            return "\n\n".join(context_parts)
        
        return ""
    
    def get_statistics(self) -> dict:
        """
        Get comprehensive statistics about the chat session.
        
        Returns:
            Statistics dictionary
        """
        history_stats = self.history.get_statistics()
        model_info = self.openai.get_model_info()
        
        rag_stats = {}
        if self.enable_rag and self.rag:
            documents = self.rag.list_documents()
            rag_stats = {
                'documents_loaded': len(documents),
                'documents': documents
            }
        
        return {
            'conversation': history_stats,
            'model': model_info,
            'rag': rag_stats,
            'enable_rag': self.enable_rag
        }
    
    def clear_history(self):
        """Clear conversation history."""
        self.history.clear()
        return "✓ Conversation history cleared"
    
    def clear_documents(self):
        """Clear all loaded documents."""
        if self.enable_rag:
            self.rag.clear_documents()
            return "✓ All documents removed"
        return "RAG not enabled"
    
    def list_documents(self) -> List[dict]:
        """Get list of loaded documents."""
        if self.enable_rag and self.rag:
            return self.rag.list_documents()
        return []
    
    def export_conversation(self) -> str:
        """Export conversation as text."""
        return self.history.export_conversation()
    
    def set_model(self, model: str):
        """Switch to a different model."""
        self.openai.set_model(model)
    
    def set_temperature(self, temperature: float):
        """Set model temperature."""
        self.openai.set_temperature(temperature)
    
    def multi_turn_conversation(self, initial_message: str) -> None:
        """
        Start an interactive multi-turn conversation.
        
        Args:
            initial_message: Initial user message
        """
        print("\n" + "="*60)
        print("AI CHAT INTERFACE - Multi-turn Conversation")
        print("="*60)
        print("Commands: 'exit' (quit), 'clear' (clear history), 'stats' (show statistics)")
        print("=" * 60 + "\n")
        
        # Start with initial message
        if initial_message:
            print(f"You: {initial_message}")
            response, metadata = self.chat(initial_message)
            print(f"\nAssistant: {response}\n")
        
        # Continue conversation
        while True:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'exit':
                print("\n👋 Goodbye!")
                break
            
            if user_input.lower() == 'clear':
                self.clear_history()
                print("✓ History cleared\n")
                continue
            
            if user_input.lower() == 'stats':
                stats = self.get_statistics()
                print("\n📊 STATISTICS:")
                print(f"  Messages: {stats['conversation']['total_messages']}")
                print(f"  Total tokens (API): {stats['conversation']['api_total_tokens']}")
                if stats['rag']['documents_loaded']:
                    print(f"  Documents loaded: {stats['rag']['documents_loaded']}")
                print()
                continue
            
            # Regular chat
            print()
            response, metadata = self.chat(user_input)
            print(f"Assistant: {response}\n")
            
            if not metadata['success']:
                print(f"[Note: {metadata['error']}]\n")
