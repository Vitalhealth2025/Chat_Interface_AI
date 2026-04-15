"""
Simple example script demonstrating the AI Chat Interface.
Run this to test the basic functionality.
"""

from chat_interface import AIChat
import os


def main():
    """Run example chat."""
    
    print("\n" + "="*70)
    print("AI CHAT INTERFACE - EXAMPLE USAGE")
    print("="*70)
    
    # Initialize chat
    print("\n1. Initializing chat interface...")
    try:
        chat = AIChat()
        print("✓ Chat interface ready!")
    except ValueError as e:
        print(f"✗ Error: {e}")
        print("\nPlease set your OpenAI API key:")
        print("  - Create/update .env file with: OPENAI_API_KEY=sk-...")
        print("  - Or set environment variable: set OPENAI_API_KEY=sk-...")
        return
    
    # Load sample documents if they exist
    print("\n2. Loading documents...")
    sample_docs = []
    
    if os.path.exists("sample_document.txt"):
        result = chat.load_document("sample_document.txt")
        if result:
            sample_docs.append("sample_document.txt")
            print("✓ sample_document.txt loaded")
    
    if os.path.exists("sample_data.md"):
        result = chat.load_document("sample_data.md")
        if result:
            sample_docs.append("sample_data.md")
            print("✓ sample_data.md loaded")
    
    if not sample_docs:
        print("ℹ No sample documents found (optional)")
    
    # Example conversations
    print("\n3. Running example conversations...\n")
    print("-" * 70)
    
    # Example 1: Simple query
    print("\n[EXAMPLE 1] Simple Query")
    print("User: What is the importance of data engineering in AI?")
    response, metadata = chat.chat("What is the importance of data engineering in AI?")
    print(f"Assistant: {response}")
    print(f"Tokens used: {metadata['tokens']['total']}")
    
    # Example 2: Follow-up with context
    print("\n" + "-" * 70)
    print("\n[EXAMPLE 2] Follow-up Question (maintains history)")
    print("User: Can you elaborate on that?")
    response, metadata = chat.chat("Can you elaborate on that?")
    print(f"Assistant: {response}")
    print(f"Tokens used: {metadata['tokens']['total']}")
    
    # Example 3: If documents loaded, ask about them
    if sample_docs:
        print("\n" + "-" * 70)
        print("\n[EXAMPLE 3] Document-Based Query (uses RAG)")
        print("User: What information from the documents is most relevant?")
        response, metadata = chat.chat("What information from the documents is most relevant?")
        print(f"Assistant: {response}")
        print(f"Tokens used: {metadata['tokens']['total']}")
        print(f"RAG used: {metadata['rag_used']}")
    
    # Show statistics
    print("\n" + "-" * 70)
    print("\n4. CONVERSATION STATISTICS:\n")
    stats = chat.get_statistics()
    
    conv = stats['conversation']
    print(f"Total messages: {conv['total_messages']}")
    print(f"  - User messages: {conv['user_messages']}")
    print(f"  - Assistant messages: {conv['assistant_messages']}")
    print(f"Token usage:")
    print(f"  - Input tokens: {conv['api_input_tokens']}")
    print(f"  - Output tokens: {conv['api_output_tokens']}")
    print(f"  - Total: {conv['api_total_tokens']}")
    
    model = stats['model']
    print(f"\nModel: {model['model']}")
    print(f"Temperature: {model['temperature']}")
    print(f"Total API calls: {model['total_api_calls']}")
    
    if sample_docs:
        rag = stats['rag']
        print(f"\nRAG Status:")
        print(f"  - Documents loaded: {rag['documents_loaded']}")
        for doc in rag['documents']:
            print(f"    • {doc['filename']}: {doc['chunks']} chunks, ~{doc['tokens']} tokens")
    
    # Interactive mode
    print("\n" + "="*70)
    print("5. INTERACTIVE MODE")
    print("="*70)
    chat.multi_turn_conversation("")


if __name__ == "__main__":
    main()
