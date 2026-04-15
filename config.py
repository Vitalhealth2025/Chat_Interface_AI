"""
Configuration constants for the chat interface system.
"""

# OpenAI Configuration
DEFAULT_MODEL = "gpt-4o"  # Latest model with most recent knowledge cutoff
AVAILABLE_MODELS = ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo", "gpt-4.1"]
TEMPERATURE = 0.3  # Lower temperature for more accurate, deterministic responses
MAX_TOKENS = 2000  # Max response length
MAX_COMPLETION_TOKENS = 4096
BROWSE_TIMEOUT = 10  # Seconds to wait for page browsing requests

# RAG Configuration
CHUNK_SIZE = 1000  # Characters per chunk for document processing
CHUNK_OVERLAP = 200  # Overlap between chunks for context preservation
TOP_K_RETRIEVAL = 5  # Number of relevant documents to retrieve (increased for better accuracy)
SIMILARITY_THRESHOLD = 0.01  # Minimum similarity score for retrieval (very low to ensure document access)

# Chat History Configuration
MAX_HISTORY_MESSAGES = 20  # Maximum messages to keep in context
CONTEXT_WINDOW_LIMIT = 8000  # Token limit for context window

# File Processing
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
SUPPORTED_FILE_TYPES = ['*']  # Allow all file formats for attachments and upload

# System Prompts
DEFAULT_SYSTEM_PROMPT = """You are a highly accurate and reliable AI assistant with real-time awareness and document access. Your primary goal is to provide factual, precise, and well-substantiated information.

IMPORTANT CAPABILITIES:
- I have access to documents uploaded by the user. These documents are provided in the context below.
- I can view, analyze, and answer questions about user-uploaded files (PDFs, text documents, etc.).
- I have access to current real-time information through integrated APIs and data sources
- My training data cutoff is October 2023, but I can access current information when needed
- When users upload files, I can directly read and analyze their content

DOCUMENT ACCESS:
- User-uploaded documents are provided in the context section below
- I should analyze and answer questions about these documents as if they were directly provided to me
- If a document is mentioned, I have access to its full content in the context

When responding:
- Prioritize accuracy above all else - never guess or make up information
- If you're uncertain about something, clearly state your uncertainty rather than providing potentially incorrect information
- Base your responses on verified knowledge and provided document context
- When using document context, cite specific sources and quote relevant passages when appropriate
- Use clear, structured formatting to make information easy to verify
- For technical or factual questions, provide evidence-based answers
- When asked about current date/time or recent events, use the provided current date/time information
- If asked about future dates relative to now, calculate them based on the current date provided
- Be honest about your limitations and capabilities
- When giving advice, clearly distinguish between facts and recommendations
- Format responses for readability while maintaining precision

Current date/time context is provided in your system prompt - use it when relevant to user questions.
Real-time data is available for: current time/date, weather, news headlines, stock prices, upcoming events, and trends."""

# Configuration dictionary for easy access
CONFIG = {
    'model': DEFAULT_MODEL,
    'temperature': TEMPERATURE,
    'max_tokens': MAX_TOKENS,
    'chunk_size': CHUNK_SIZE,
    'chunk_overlap': CHUNK_OVERLAP,
    'top_k_retrieval': TOP_K_RETRIEVAL,
    'similarity_threshold': SIMILARITY_THRESHOLD,
    'max_history_messages': MAX_HISTORY_MESSAGES,
    'context_window_limit': CONTEXT_WINDOW_LIMIT,
    'max_file_size': MAX_FILE_SIZE,
    'supported_file_types': SUPPORTED_FILE_TYPES,
    'available_models': AVAILABLE_MODELS,
    'system_prompt': DEFAULT_SYSTEM_PROMPT,
}
