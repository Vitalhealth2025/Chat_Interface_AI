from chat_interface import AIChat

chat = AIChat()
# Load a document
chat.load_document('DESIGN_PROCESS.txt')

# Test chat with document-based query
response, metadata = chat.chat('What are the project goals?', use_rag=True)

print('Response:', response[:300])
print('Metadata:')
print('  RAG used:', metadata.get('rag_used'))
print('  Documents count:', metadata.get('documents_count'))
print('  Success:', metadata.get('success'))
