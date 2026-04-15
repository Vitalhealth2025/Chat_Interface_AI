# AI Chat Interface with RAG Pipeline

A production-ready chat system demonstrating efficient AI integration with conversation history management, document retrieval-augmented generation (RAG), and optimal token usage.

## 🎯 Project Overview

This project implements a complete chat workflow suitable for business environments that:

- **Maintains Chat History** - Efficiently tracks conversation context
- **Implements RAG Pipeline** - Retrieves information from documents to enhance responses
- **Supports File Attachments** - Processes TXT, PDF, MD, JSON, CSV, and other file formats
- **Enables Web Browsing** - Browse URLs and incorporate web content into responses
- **Provides Model Selection** - Switch between available OpenAI models dynamically
- **Optimizes Token Usage** - Minimizes API costs through smart pruning and batching
- **Uses OpenAI SDK** - Official Python library for reliable API integration

## 📋 Prerequisites

- **Python 3.9+** installed on your system
- **OpenAI API Key** - Get one from [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- **Required packages** - Install using:
  ```bash
  pip install -r requirements.txt
  ```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file in the project root:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

Or set environment variable (Windows PowerShell):
```powershell
$env:OPENAI_API_KEY = "sk-..."
```

### 3. Run Interactive Chat
```bash
python example.py
```

### 4. Run Jupyter Notebook
```bash
jupyter notebook ai_chat_demo.ipynb
```

## 🔧 Usage Workflows

### File Upload and Attachment Management
- **Upload Files**: Use the web interface to upload documents of any file format. The system will attempt to extract readable text for RAG processing.
- **View Attachments**: In the sidebar, click "View" next to any loaded document to see its extracted content in the chat area.
- **Supported Formats**: All file types are accepted, with best-effort text extraction for PDFs, DOCX, and other formats.

### Web Browsing
- **Browse URLs**: Enter a URL in the sidebar's "Web Browsing" section and click "Browse URL".
- **Content Integration**: The browsed page content is automatically loaded as an attachment and can be used in RAG for enhanced responses.

### Model Selection
- **Switch Models**: Use the "Model Selection" dropdown in the sidebar to choose between available models (gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-3.5-turbo).
- **Real-time Switching**: Model changes take effect immediately for subsequent messages.

### Chat Interface
- **Start New Chat**: Click "New Chat" to clear history and begin fresh.
- **View History**: Recent chats are listed in the sidebar for reference.
- **Real-time Responses**: Messages are processed with current date/time context and document retrieval when relevant.

## 📁 Project Structure

```
Chat_Interface_AI/
├── config.py                    # Configuration constants
├── utils.py                     # Text processing utilities
├── rag_processor.py             # RAG pipeline implementation
├── chat_history.py              # Chat history management
├── openai_integration.py        # OpenAI SDK wrapper
├── chat_interface.py            # Main chat application
├── ai_chat_demo.ipynb          # Comprehensive tutorial notebook
├── example.py                   # Runnable example script
├── sample_document.txt          # Sample document for RAG testing
├── sample_data.md              # Sample markdown document
├── requirements.txt             # Python dependencies
├── .env                        # API key configuration (create this)
└── README.md                   # This file
```

## 📚 Core Components

### 1. **config.py** - Configuration Management
Central configuration for the entire system:
- Model selection (default: `gpt-4o-mini` for cost-efficiency)
- Temperature and token limits
- RAG chunk size and retrieval settings
- Chat history limits
- Supported file types

### 2. **utils.py** - Utility Functions
Helper functions for text processing:
- `split_text_into_chunks()` - Split documents into overlapping chunks
- `extract_text_from_file()` - Extract text from various file formats
- `clean_text()` - Normalize and sanitize text
- `calculate_token_estimate()` - Estimate token counts
- `format_document_context()` - Format retrieved documents for display

### 3. **rag_processor.py** - RAG Pipeline
Retrieval-Augmented Generation implementation:
- `SimpleEmbedding` - Word-frequency-based embeddings (production-ready can use OpenAI embeddings)
- `RAGProcessor` - Main RAG class for document storage and retrieval
- Document chunking and similarity scoring
- Efficient retrieval with configurable top-k and threshold

### 4. **chat_history.py** - Conversation Management
Efficient chat history with context windowing:
- Maintains conversation history with timestamps
- Automatic pruning to respect message and token limits
- Token usage tracking (input/output)
- Conversation statistics and export functionality

### 5. **openai_integration.py** - OpenAI SDK Wrapper
Streamlined OpenAI integration:
- Simple client initialization with error handling
- `create_completion()` - Make API calls with token tracking
- `create_completion_with_context()` - RAG-aware API calls
- `stream_completion()` - Stream responses in real-time
- Usage statistics tracking

### 6. **chat_interface.py** - Main Application
Complete chat system orchestrating all components:
- `AIChat` class - Main interface combining history, RAG, and OpenAI
- `load_document()` - Add files to RAG pipeline
- `chat()` - Main chat function with history and RAG
- `multi_turn_conversation()` - Interactive conversation mode
- Statistics and export functions

## 🔑 Key Features

### 1. Chat History Management ✅
- **Efficient Context Windowing**: Maintains recent messages to stay within token limits
- **Automatic Pruning**: Removes old messages when history exceeds thresholds
- **Token Tracking**: Estimates tokens for each message for cost awareness
- **Timestamp Tracking**: Records when each message was sent for audit trails
- **Conversation Export**: Save conversations for analysis or compliance

**Example:**
```python
from chat_interface import AIChat

chat = AIChat()
response, metadata = chat.chat("What is machine learning?")
stats = chat.get_statistics()
print(f"Total API tokens: {stats['conversation']['api_total_tokens']}")
```

### 2. RAG Pipeline 🔍
- **Document Storage**: Store and index multiple documents
- **Semantic Retrieval**: Find relevant information using similarity scoring
- **Chunk-Based Processing**: Split documents into manageable chunks with overlap
- **Token-Aware Context**: Include only as much document context as token limit allows
- **Multiple Format Support**: Handle TXT, MD, JSON, CSV, and PDF files

**Example:**
```python
chat = AIChat(enable_rag=True)
chat.load_document("research_paper.pdf")
response, metadata = chat.chat("What are the main findings?")
# Response will include relevant sections from the document
```

### 3. Token Optimization ⚡
- **Pre-Call Estimation**: Estimate tokens before making API calls
- **History Pruning**: Keep only recent messages to minimize token usage
- **Chunk Optimization**: Limit document context to available token budget
- **Usage Tracking**: Monitor input/output token consumption
- **Cost Awareness**: Calculate approximate API costs

**Efficiency Metrics:**
- Default token limit: 8000
- Max messages in history: 20
- Top documents retrieved: 3
- Chunk size: 1000 characters with 200 char overlap

### 4. File Attachment Support 📎
- **Multiple Formats**: TXT, PDF, MD, JSON, CSV
- **Automatic Extraction**: Convert files to processable text
- **Large File Handling**: Process files up to 10 MB
- **Batch Loading**: Add multiple documents to RAG pipeline
- **Easy Interface**: Simple `load_document()` method

**Supported Formats:**
```python
# Text files
chat.load_document("document.txt")
chat.load_document("notes.md")

# Data files
chat.load_document("data.json")
chat.load_document("data.csv")

# PDF documents
chat.load_document("paper.pdf")  # Requires PyPDF2
```

### 5. Multi-Turn Conversations 💬
- **Context Awareness**: Each message understands the full conversation history
- **Stateful Interface**: System remembers previous exchanges
- **Efficient Memory**: Prunes history automatically to manage tokens
- **Interactive Mode**: Multi-turn conversation in terminal

## 💡 Usage Examples

### Example 1: Simple Chat
```python
from chat_interface import AIChat

# Initialize
chat = AIChat()

# Ask a question
response, metadata = chat.chat("Explain quantum computing")
print(response)
print(f"Tokens used: {metadata['tokens']['total']}")
```

### Example 2: Multi-Turn Conversation with Context
```python
chat = AIChat()

# First turn
response1, _ = chat.chat("What is an API?")
print(response1)

# Second turn - system remembers first message
response2, _ = chat.chat("How does that relate to REST?")
print(response2)

# View conversation
stats = chat.get_statistics()
print(f"Messages in history: {stats['conversation']['total_messages']}")
```

### Example 3: RAG with Documents
```python
chat = AIChat(enable_rag=True)

# Load documents
chat.load_document("company_handbook.pdf")
chat.load_document("policies.md")

# Query will automatically pull relevant information
response, metadata = chat.chat("What is the vacation policy?")
print(response)
print(f"Documents retrieved: {metadata['documents_retrieved']}")
print(f"RAG used: {metadata['rag_used']}")
```

### Example 4: Interactive Session
```python
chat = AIChat()
chat.multi_turn_conversation("Start by explaining how AI works")
# User gets interactive prompt and can continue typing queries
```

### Example 5: Batch Processing
```python
chat = AIChat(enable_rag=True)

# Load multiple documents
documents = ['paper1.pdf', 'paper2.md', 'data.json']
for doc in documents:
    chat.load_document(doc)

# Ask questions that use all documents
queries = [
    "What are the main findings?",
    "How does this relate to existing research?",
    "What are the limitations?"
]

for query in queries:
    response, metadata = chat.chat(query)
    print(f"Q: {query}")
    print(f"A: {response}\n")

# Get final statistics
stats = chat.get_statistics()
print(stats)
```

## ⚙️ Configuration Guide

### Model Selection
Configure in `config.py`:

| Model | Speed | Cost | Best For |
|-------|-------|------|----------|
| `gpt-4o-mini` | ⚡⚡⚡ | $ | Most use cases (default) |
| `gpt-4o` | ⚡⚡ | $$ | Complex reasoning |
| `gpt-4-turbo` | ⚡⚡ | $$$ | Advanced tasks |
| `gpt-3.5-turbo` | ⚡⚡⚡⚡ | $ | Simple tasks only |

### Efficiency Settings
Adjust these values in `config.py`:

```python
# More aggressive pruning = lower costs, less context
MAX_HISTORY_MESSAGES = 10  # Default: 20
CONTEXT_WINDOW_LIMIT = 4000  # Default: 8000
CHUNK_SIZE = 500  # Default: 1000 (smaller = faster retrieval)
TOP_K_RETRIEVAL = 1  # Default: 3 (fewer docs = less tokens)

# More forgiving settings = higher quality, higher cost
TEMPERATURE = 0.9  # Default: 0.7 (higher = more creative)
MAX_TOKENS = 4000  # Default: 2000 (larger = longer responses)
```

### Temperature Tuning
- **0.0** - Deterministic, focused responses (good for factual queries)
- **0.5-0.7** - Balanced (default - good for most tasks)
- **1.0** - Creative, varied responses
- **1.5+** - Very creative, potentially incoherent

## 📊 Performance Optimization

### Token Estimation
Rough estimates (actual values from API response):
- **Text**: ~1 token per 4 characters
- **Conversation overhead**: ~50 tokens per turn
- **RAG context**: ~1 token per 4 characters

### Cost Calculation
With gpt-4o-mini (2024 pricing):
- Input: $0.15 per 1M tokens
- Output: $0.60 per 1M tokens

**Estimate:** Average chat turn with RAG ≈ 300-500 tokens = $0.00008-0.0003

### Performance Tips
1. **Use Smaller Models**: `gpt-4o-mini` is faster and cheaper
2. **Limit History**: Keep only recent messages (reduce MAX_HISTORY_MESSAGES)
3. **Optimize Documents**: Use well-structured, concise documents
4. **Batch Requests**: Process multiple queries in succession (reuse conversation)
5. **Monitor Tokens**: Check statistics regularly to catch runaway costs

## 🔍 How RAG Works

1. **Document Loading**: File is read and split into chunks
2. **Chunk Generation**: Text split with overlaps for context continuity  
3. **Embedding**: Each chunk converted to word-frequency embedding
4. **Query Processing**: User query also embedded
5. **Similarity Scoring**: Compare query embedding to all chunk embeddings
6. **Retrieval**: Top-K most similar chunks selected
7. **Context Injection**: Retrieved chunks added to system prompt
8. **Response Generation**: Model generates response using retrieved context

**Why this improves responses:**
- Grounds answers in actual document content
- Reduces hallucinations from knowledge cutoff
- Provides specific, cited information
- Maintains conversation history for follow-ups

## 🐛 Troubleshooting

### Problem: "No API key provided"
**Solution:**
1. Create `.env` file with `OPENAI_API_KEY=sk-...`
2. Or set environment variable:
   ```powershell
   $env:OPENAI_API_KEY = "sk-..."
   ```
3. Verify it's set:
   ```python
   import os
   print(os.getenv('OPENAI_API_KEY'))
   ```

### Problem: "Rate limit exceeded"
**Solution:**
1. Wait 60 seconds before retrying
2. Upgrade API plan for higher rate limits
3. Implement exponential backoff (in next version)
4. Use `gpt-4o-mini` to stay within free tier limits

### Problem: "Out of token limit"
**Solution:**
1. Reduce `MAX_HISTORY_MESSAGES` in `config.py`
2. Lower `TOP_K_RETRIEVAL` for fewer documents
3. Smaller `CHUNK_SIZE` for more specific retrieval
4. Use `gpt-4o-mini` instead of `gpt-4o`

### Problem: "PDF not extracting text"
**Solution:**
```bash
pip install PyPDF2
```
Note: Scanned PDFs (images) won't extract text. Use OCR tool first.

### Problem: High token usage
**Solution:**
1. Check with `chat.get_statistics()`
2. Enable history pruning
3. Reduce `max_tokens` setting
4. Limit document context size
5. Use simpler queries

## 📚 Learning Resources

### Understanding Chat APIs
- [OpenAI Chat Completions](https://platform.openai.com/docs/guides/gpt)
- [Token Counter Tool](https://platform.openai.com/tokenizer)
- [Model Comparison](https://platform.openai.com/docs/models)

### RAG Concepts
- [What is RAG?](https://blogs.nvidia.com/blog/what-is-retrieval-augmented-generation-rag/)
- [Vector Embeddings](https://platform.openai.com/docs/guides/embeddings)
- [Semantic Search](https://arxiv.org/abs/1908.10396)

### Production Considerations
- **Scaling**: Use LangChain or LlamaIndex for production
- **Vector DB**: Consider Pinecone, Weaviate, or Milvus
- **Caching**: Implement response caching for repeated queries
- **Monitoring**: Add logging and error tracking
- **Rate Limiting**: Implement queue-based processing

## 📋 Assignment Completion Checklist

This implementation fulfills all requirements:

- ✅ **Chat History**: `ChatHistory` class maintains conversation with auto-pruning
- ✅ **Efficiency**: Token tracking, history limits, chunk optimization
- ✅ **OpenAI SDK**: Uses official `openai` package v1.0+
- ✅ **RAG Pipeline**: Complete implementation with chunking, embedding, retrieval
- ✅ **File Attachments**: Support for TXT, PDF, MD, JSON, CSV

### What Each Component Demonstrates

| Component | Learns | Key File |
|-----------|--------|----------|
| Chat History | State management, memory efficiency | [chat_history.py](chat_history.py) |
| RAG | Semantic search, document retrieval | [rag_processor.py](rag_processor.py) |
| Token Management | Cost optimization, API limits | [utils.py](utils.py) |
| File Processing | Format handling, text extraction | [utils.py](utils.py) |
| API Integration | SDK usage, error handling | [openai_integration.py](openai_integration.py) |
| Orchestration | System design, component coordination | [chat_interface.py](chat_interface.py) |

## 🔗 Files Reference

### Main Files
- [config.py](config.py) - All configuration constants
- [chat_interface.py](chat_interface.py) - Main `AIChat` class
- [openai_integration.py](openai_integration.py) - OpenAI wrapper
- [rag_processor.py](rag_processor.py) - RAG implementation
- [chat_history.py](chat_history.py) - History management
- [utils.py](utils.py) - Helper functions

### Example & Demo
- [example.py](example.py) - Runnable example script
- [ai_chat_demo.ipynb](ai_chat_demo.ipynb) - Interactive tutorial notebook

### Sample Data
- [sample_document.txt](sample_document.txt) - Basic text sample
- [sample_data.md](sample_data.md) - Markdown sample

## 📝 License

These examples are provided for educational purposes.

## 🤝 Contributing

To extend this system:
1. Implement streaming responses for real-time output
2. Add OpenAI embeddings instead of simple word-frequency
3. Integrate with vector databases (Pinecone, Weaviate)
4. Add conversation summarization for longer sessions
5. Implement function calling for tool integration

## ❓ FAQ

**Q: Can I use this in production?**
A: Yes, but consider upgrading embeddings to OpenAI embeddings and using a vector database for large document collections.

**Q: How do I reduce costs?**
A: Use `gpt-4o-mini`, reduce `MAX_TOKENS`, limit document retrieval, and prune history aggressively.

**Q: Can I add more documents?**
A: Yes! Call `chat.load_document(path)` for each file. System handles multiple documents automatically.

**Q: How do I export conversations?**
A: Use `chat.export_conversation()` to get formatted text output.

**Q: Can I change the AI behavior?**
A: Yes! Modify `SYSTEM_PROMPT` in `openai_integration.py` or pass custom prompt to chat methods.

---

**Last Updated**: March 31, 2026
**Version**: 1.0
**Python**: 3.9+
**OpenAI SDK**: 1.0+
