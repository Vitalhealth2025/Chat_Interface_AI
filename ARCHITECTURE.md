# System Architecture & Design Patterns

## 🏗️ Overall Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AIChat (Main Interface)                  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ - Orchestrates all components                         │  │
│  │ - Manages conversation flow                           │  │
│  │ - Handles file attachments                            │  │
│  │ - Provides statistics and export                      │  │
│  └───────────────────────────────────────────────────────┘  │
└──────┬──────────────┬──────────────────┬────────────────────┘
       │              │                  │
   ┌───▼───┐    ┌─────▼─────┐    ┌──────▼───────┐
   │ OpenAI│    │    RAG    │    │Chat History  │
   │ Integration│ Processor │    │Management    │
   └───────┘    └───────────┘    └──────────────┘
       │              │                  │
┌──────▼──────────────▼──────────────────▼─────────┐
│           Utility Functions & Config             │
│ - Text processing      - Token estimation         │
│ - File handling        - Configuration constants  │
│ - Text chunking        - Embedding functions      │
└─────────────────────────────────────────────────┘
```

## 🔄 Data Flow

### Single-Turn Query Flow
```
User Input
    ↓
ChatHistory.add_message('user')
    ↓
RAG.retrieve_relevant_chunks() [if docs loaded]
    ↓
OpenAI.create_completion_with_context()
    ↓
[API Call to OpenAI]
    ↓
ChatHistory.add_message('assistant')
    ↓
ChatHistory.update_token_usage()
    ↓
Return Response + Metadata
```

### Multi-Turn Flow
```
Turn 1:
  User Input → History → RAG → API → Response → History

Turn 2:
  User Input → History [includes Turn 1]
            → RAG [full context available]
            → API [with full conversation]
            → Response → History

Turn 3+:
  Same as Turn 2, but older messages auto-pruned if exceeding limit
```

## 🧩 Component Interactions

### ChatHistory & OpenAI
```
ChatHistory                      OpenAI
┌──────────────────┐           ┌──────────────────┐
│ messages: List   │──Format───▶│ Receives formatted
│ max_messages     │  as        │ messages list
│ token_usage      │  list      │ with proper roles
└──────────────────┘   pair     └──────────────────┘
     ▲                (user+
     │             assistant)
     │
  update_token_usage()
  (tracks API costs)
```

### RAG & ChatHistory
```
RAGProcessor                     ChatHistory
┌──────────────────┐           ┌──────────────────┐
│ documents[]      │           │ Provides recent
│ embeddings[]     │◀─Query────│ messages for
│ chunks[]         │           │ context awareness
│                  │           │
│ retrieve()       │───Result──▶│ May include docs
│ format_context() │           │ in system prompt
└──────────────────┘           └──────────────────┘
```

### OpenAI & RAG
```
OpenAI                           RAG
┌──────────────────┐           ┌──────────────────┐
│ create_completion│◀─Context─┤ Format retrieved
│ _with_context()  │           │ documents for
│                  │           │ inclusion in
│ Receives context │           │ system prompt
│ and merges into  │           │
│ system prompt    │           │
└──────────────────┘           └──────────────────┘
```

## 📊 Token Flow & Management

```
┌─────────────────────────────────────────────────────────┐
│           Token Aware Message Processing                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. New message arrives                                │
│     ↓                                                   │
│  2. Estimate tokens: len(text) // 4                    │
│     ↓                                                   │
│  3. Check total_tokens vs CONTEXT_WINDOW_LIMIT         │
│     ↓                                                   │
│  4. If exceeding: Remove oldest message                │
│     ↓                                                   │
│  5. Store message + token count                        │
│     ↓                                                   │
│  6. API call made                                      │
│     ↓                                                   │
│  7. Receive actual token counts                        │
│     ↓                                                   │
│  8. Update token_usage tracking                        │
│     ↓                                                   │
│  9. User can check: get_statistics()                   │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## 🔍 RAG Process Detail

```
Document Loading:
┌─────────────────────────────────────┐
│ Raw File                            │
│ (PDF/TXT/MD/JSON/CSV)              │
│                                     │
│ ↓ extract_text_from_file()         │
│                                     │
│ Raw Text String                     │
│                                     │
│ ↓ clean_text()                     │
│                                     │
│ Cleaned Text                        │
│                                     │
│ ↓ split_text_into_chunks()         │
│                                     │
│ Chunk1, Chunk2, Chunk3...          │
│                                     │
│ ↓ SimpleEmbedding.embed()          │
│                                     │
│ Vector representations              │
│ Store in RAGProcessor               │
└─────────────────────────────────────┘

Query Execution:
┌─────────────────────────────────────┐
│ User Query                          │
│                                     │
│ ↓ embed(query)                     │
│                                     │
│ Query vectors                       │
│                                     │
│ ↓ For each document chunk:         │
│   cosine_similarity()              │
│                                     │
│ Similarity scores                   │
│                                     │
│ ↓ Sort & filter (top_k, threshold) │
│                                     │
│ Most relevant chunks                │
│                                     │
│ ↓ format_document_context()        │
│                                     │
│ Formatted context string            │
│ (included in system prompt)         │
└─────────────────────────────────────┘
```

## 🎯 Design Patterns Used

### 1. Facade Pattern (AIChat)
```python
# Complex subsystems hidden behind simple interface
chat = AIChat()  # Single point of interaction
chat.chat(message)  # Simple method does complex work internally
# Internally: history → RAG → API → formatting → statistics
```

### 2. Strategy Pattern (RAGProcessor)
```python
# Can swap embedding strategies
# Current: SimpleEmbedding (word frequency)
# Future: OpenAI embeddings, SentenceTransformers, etc.
```

### 3. Observer Pattern (ChatHistory)
```python
# ChatHistory tracks changes
# Token usage updates when messages added
# Statistics automatically calculated
```

### 4. Builder Pattern (Message Construction)
```python
# Messages built step-by-step
msg = {'role': 'user', 'content': text}
msg['timestamp'] = now
msg['tokens'] = estimate
msg['metadata'] = {...}
```

## 🔐 Error Handling Strategy

```
┌──────────────────────────────────────────────┐
│    Error Handling Hierarchy                 │
├──────────────────────────────────────────────┤
│                                              │
│  Try OpenAI API Call                        │
│    ↓                                         │
│  APIConnectionError?                        │
│    → Return error metadata                   │
│    ↓                                         │
│  RateLimitError?                            │
│    → Return error message                    │
│    → User can retry after delay              │
│    ↓                                         │
│  AuthenticationError?                       │
│    → Suggest checking API key                │
│    ↓                                         │
│  Generic Exception?                         │
│    → Return formatted error                  │
│    ↓                                         │
│  Success ✓                                   │
│    → Update history, return response         │
│                                              │
└──────────────────────────────────────────────┘
```

## 💾 State Management

### ChatHistory State
```
messages: [
  {
    'role': 'user',
    'content': 'text',
    'timestamp': 'ISO-format',
    'tokens': 50,
    'metadata': {
      'rag_used': True,
      'context_chars': 1000
    }
  },
  ...
]

token_usage: {
  'input': 1200,
  'output': 800
}
```

### RAGProcessor State
```
documents: [
  {
    'id': 0,
    'filename': 'doc.pdf',
    'chunks': [chunk1, chunk2, ...],
    'embeddings': [vec1, vec2, ...],
    'token_count': 2000
  },
  ...
]
```

## 🚀 Scalability Considerations

### Current (Simple) Implementation
- ✅ Works well for: < 100 documents, < 50 users
- ✅ Minimal dependencies
- ✅ No external services needed

### Production Scaling
```
Simple Implementation          Scale to Production
┌──────────────────┐          ┌──────────────────────┐
│ SimpleEmbedding  │──────────▶│ OpenAI Embeddings    │
│ (word frequency) │          │ (semantic similarity)│
└──────────────────┘          └──────────────────────┘

┌──────────────────┐          ┌──────────────────────┐
│ In-memory docs   │──────────▶│ Vector Database      │
│ (RAGProcessor)   │          │ (Pinecone/Weaviate)  │
└──────────────────┘          └──────────────────────┘

┌──────────────────┐          ┌──────────────────────┐
│ Single instance  │──────────▶│ Load balancer        │
│ (one process)    │          │ Multiple instances   │
└──────────────────┘          └──────────────────────┘

┌──────────────────┐          ┌──────────────────────┐
│ No caching       │──────────▶│ Redis caching        │
│ (recompute each) │          │ (fast retrieval)     │
└──────────────────┘          └──────────────────────┘
```

## 🧪 Testing Strategy

### Unit Tests Should Cover
1. **Text Processing**: chunk_text(), clean_text()
2. **Token Estimation**: calculate_token_estimate()
3. **Embeddings**: SimpleEmbedding similarity (known inputs)
4. **History**: add_message(), pruning logic, statistics
5. **RAG**: document loading, retrieval scoring

### Integration Tests
1. Document load → retrieve → format context
2. Chat message → history → API call → response
3. Multi-turn with different document counts
4. Token limits respected during pruning

### Load Tests
1. 100 documents → retrieval performance
2. Concurrent API calls → token tracking accuracy
3. Long history → pruning efficiency
4. Large documents → chunking correctness

## 🔄 Extension Points

### Priority 1 (Recommended Upgrades)
1. Add Redis caching for repeated queries
2. Switch to OpenAI embeddings for better accuracy
3. Implement prompt compression for long histories
4. Add logging throughout

### Priority 2 (Production Ready)
1. Vector database integration (Pinecone, Weaviate)
2. Streaming responses for real-time interaction
3. Conversation summarization for very long chats
4. Function calling for tool integration

### Priority 3 (Advanced)
1. Multi-user session management
2. Fine-tuned embeddings on domain data
3. Conversation branching (explore "what if" paths)
4. Multi-language support

---

**Architecture Purpose**: Balance simplicity (learn how it works) with production patterns (use in real systems)

Last Updated: March 31, 2026
