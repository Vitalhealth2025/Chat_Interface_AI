from chat_interface import AIChat

# Create a chat instance
chat = AIChat()

# Add a test document to RAG
test_doc_path = 'DESIGN_PROCESS.txt'
result = chat.load_document(test_doc_path)

if result:
    print('Document loaded successfully')
    print(f'Document ID: {result.get("id")}')
    print(f'Chunks: {result.get("chunk_count")}')
    print(f'Tokens: {result.get("token_count")}')
    
    # Test RAG retrieval
    test_query = 'what is the project goal'
    rag_context = chat.rag.get_document_context(test_query)
    
    if rag_context and 'RETRIEVED' in rag_context:
        print('RAG retrieval working - documents found')
        print('Retrieved context:', rag_context[:200])
    else:
        print('RAG retrieval issue - no documents retrieved')
        print('Checking direct chunk retrieval...')
        chunks = chat.rag.retrieve_relevant_chunks(test_query, top_k=3, threshold=0.0)
        print(f'Chunks with threshold=0.0: {len(chunks)}')
        if chunks:
            text, score, source = chunks[0]
            print(f'First chunk score: {score:.3f}')
            print(f'Text: {text[:100]}...')
else:
    print('Document failed to load')
