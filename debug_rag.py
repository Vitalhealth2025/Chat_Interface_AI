from rag_processor import RAGProcessor

rag = RAGProcessor()
rag.add_document('sample_document.txt')

# Try different queries
queries = [
    'chat interface features',
    'key features',
    'file attachment',
    'document retrieval'
]

print("Testing RAG retrieval with different queries:")
print("=" * 50)

for query in queries:
    chunks = rag.retrieve_relevant_chunks(query, threshold=0.1)  # Lower threshold
    print(f'Query: "{query}" -> {len(chunks)} chunks found')
    if chunks:
        print(f'  Best score: {chunks[0][1]:.3f}')
        print(f'  Preview: {chunks[0][0][:80]}...')
    print()