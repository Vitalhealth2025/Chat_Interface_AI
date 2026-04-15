#!/usr/bin/env python3
"""
ChatGPT-like Interactive Chat Interface
Enhanced version with streaming-like responses and better formatting
"""

from chat_interface import AIChat
from datetime import datetime
import textwrap

class ChatGPTLike:
    """ChatGPT-style chat interface with enhanced UX"""
    
    def __init__(self):
        self.chat = AIChat()
        self.conversation_count = 0
        self.display_welcome()
    
    def display_welcome(self):
        """Show welcome message"""
        print("\n" + "=" * 70)
        print("✨ AI CHAT ASSISTANT (ChatGPT-like Interface)")
        print("=" * 70)
        print("🎯 Accuracy Features:")
        print("  • Prioritizes factual, verified information")
        print("  • Uses document context when available")
        print("  • Admits uncertainty rather than guessing")
        print("  • Low temperature for consistent responses")
        print()
        print("📝 Commands:")
        print("  • Type your question normally")
        print("  • 'new' - Start a new conversation")
        print("  • 'clear' - Clear all history")
        print("  • 'docs' - Load documents")
        print("  • 'stats' - Show conversation stats")
        print("  • 'accuracy' - Show accuracy information")
        print("  • 'exit' or 'quit' - Exit chat")
        print("=" * 70 + "\n")
    
    def format_response(self, response_text: str, metadata: dict) -> None:
        """Format and display response like ChatGPT"""
        print("\n" + "─" * 70)
        print("🤖 Assistant:")
        print("─" * 70)
        
        # Wrap text nicely
        wrapped = textwrap.fill(response_text, width=70)
        print(wrapped)
        
        print("\n" + "─" * 70)
        
        # Show metadata with accuracy indicators
        if metadata.get('success'):
            tokens = metadata.get('tokens', {})
            print(f"📊 Tokens: {tokens.get('total', 0)} | ", end="")
            if metadata.get('rag_used'):
                print("🔍 RAG: ✓ Used (Enhanced Accuracy)")
                docs_count = metadata.get('documents_count', 0)
                print(f"📚 Documents: {docs_count} available for context")
            else:
                print("💭 RAG: ✗ Not used (General Knowledge)")
        print("─" * 70 + "\n")
    
    def handle_document_loading(self):
        """Interactive document loading"""
        print("\n📁 Document Loading")
        print("─" * 70)
        print("Enter document paths (one per line, empty line to finish):")
        
        docs_loaded = 0
        while True:
            path = input(f"  Path {docs_loaded + 1}: ").strip()
            if not path:
                break
            
            if self.chat.load_document(path):
                docs_loaded += 1
                print(f"  ✓ Loaded")
            else:
                print(f"  ✗ Failed to load")
        
        if docs_loaded > 0:
            print(f"\n✓ {docs_loaded} document(s) loaded successfully\n")
        else:
            print("\nℹ No documents loaded\n")
    
    def show_stats(self):
        """Display conversation statistics"""
        stats = self.chat.get_statistics()
        
        print("\n" + "=" * 70)
        print("📊 CONVERSATION STATISTICS")
        print("=" * 70)
        
        conv = stats['conversation']
        model = stats['model']
        rag = stats['rag']
        
        print(f"Messages: {conv['total_messages']} (👤 User: {conv['user_messages']}, 🤖 Assistant: {conv['assistant_messages']})")
        print(f"Model: {model['model']} | Temp: {model['temperature']} | API Calls: {model['total_api_calls']}")
        print(f"Tokens: {model['total_tokens_used']} total | Avg/call: {model['avg_tokens_per_call']:.0f}")
        print(f"Documents: {len(rag['documents'])} loaded")
        
        if rag['documents']:
            for doc in rag['documents']:
                print(f"  • {doc['filename']}: {doc['chunks']} chunks, {doc['tokens']} tokens")
        
        print("=" * 70 + "\n")
    
    def show_accuracy_info(self):
        """Display information about accuracy features"""
        print("\n" + "=" * 70)
        print("🎯 ACCURACY & RELIABILITY FEATURES")
        print("=" * 70)
        print("🔍 System Prompt:")
        print("  • Prioritizes factual, verified information")
        print("  • Admits uncertainty rather than guessing")
        print("  • Cites sources from document context")
        print()
        print("⚙️  Technical Settings:")
        print("  • Temperature: 0.3 (low for consistency)")
        print("  • Model: GPT-4o-mini (reliable and cost-effective)")
        print("  • RAG retrieval: Top 5 most relevant chunks")
        print()
        print("📚 Document Integration:")
        print("  • Retrieves relevant context before responding")
        print("  • Shows source attribution for citations")
        print("  • Filters by semantic similarity")
        print()
        print("💡 Best Practices:")
        print("  • Load relevant documents for domain-specific questions")
        print("  • Ask specific, factual questions")
        print("  • Check metadata for RAG usage")
        print("  • Use 'stats' to monitor conversation quality")
        print("=" * 70 + "\n")
    
    def run(self):
        """Main chat loop - ChatGPT style"""
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("\n👋 Goodbye! Thanks for chatting.\n")
                    break
                
                elif user_input.lower() == 'new':
                    self.chat.clear_history()
                    self.conversation_count += 1
                    print("\n🔄 New conversation started (history cleared)\n")
                    continue
                
                elif user_input.lower() == 'clear':
                    self.chat.clear_history()
                    print("\n🧹 Conversation history cleared\n")
                    continue
                
                elif user_input.lower() == 'docs':
                    self.handle_document_loading()
                    continue
                
                elif user_input.lower() == 'stats':
                    self.show_stats()
                    continue
                
                elif user_input.lower() == 'accuracy':
                    self.show_accuracy_info()
                    continue
                
                elif user_input.lower() in ['help', '?']:
                    self.display_welcome()
                    continue
                
                # Process chat message
                print("\n⏳ Thinking...", end="", flush=True)
                response, metadata = self.chat.chat(user_input)
                print("\r" + " " * 20 + "\r", end="")  # Clear "Thinking..." message
                
                self.format_response(response, metadata)
                
            except KeyboardInterrupt:
                print("\n\n⏹️  Chat interrupted. Type 'exit' to quit.\n")
            except Exception as e:
                print(f"\n❌ Error: {str(e)}\n")

def main():
    """Start the ChatGPT-like interface"""
    chat_gpt = ChatGPTLike()
    chat_gpt.run()

if __name__ == "__main__":
    main()