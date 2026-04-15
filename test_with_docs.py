from chat_interface import AIChat
chat = AIChat()

# Load the sample documents that exist
print("Loading sample documents...")
chat.load_document("sample_document.txt")
chat.load_document("sample_data.md")

# Now ask questions about the loaded documents!
print("\nAsking about data engineering...")
response = chat.chat("What is the importance of data engineering in AI?")
print("Response:", response)

print("\nAsking about document content...")
response2 = chat.chat("Summarize the key points from the loaded documents")
print("Response:", response2)

# Show statistics
print("\n" + "="*50)
stats = chat.get_statistics()
print("STATISTICS:")
print(f"Messages: {stats['conversation']['total_messages']}")
print(f"Tokens: {stats['conversation']['total_tokens']}")
print(f"Documents loaded: {len(stats['rag']['documents'])}")
for doc in stats['rag']['documents']:
    print(f"  - {doc['filename']}: {doc['chunks']} chunks, {doc['tokens']} tokens")