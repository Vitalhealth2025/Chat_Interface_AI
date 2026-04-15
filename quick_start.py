#!/usr/bin/env python3
"""
Quick Start: Using AIChat in Your Own Code
"""

from chat_interface import AIChat

def main():
    # Initialize the chat interface
    chat = AIChat()

    # Load your documents (optional)
    # chat.load_document("path/to/your/document.pdf")
    # chat.load_document("path/to/your/data.csv")

    # Have a conversation
    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ['exit', 'quit', 'bye']:
            print("Goodbye!")
            break
        elif user_input.lower() == 'stats':
            stats = chat.get_statistics()
            print(f"\n📊 Statistics:")
            print(f"Messages: {stats['conversation']['total_messages']}")
            print(f"Tokens: {stats['conversation']['total_tokens']}")
            print(f"Documents: {len(stats['rag']['documents'])}")
            continue
        elif user_input.lower() == 'clear':
            chat.clear_history()
            print("🧹 History cleared")
            continue

        # Get AI response
        response = chat.chat(user_input)
        print(f"Assistant: {response}")

if __name__ == "__main__":
    main()