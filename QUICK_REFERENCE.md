# Quick Reference Guide

## 🚀 5-Minute Start

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set API Key
Create `.env` file:
```
OPENAI_API_KEY=sk-your-key-from-openai-platform
```

### Step 3: Run Example
```bash
python example.py
```

---

## 📖 Common Tasks

### Task 1: Simple Question & Answer
```python
from chat_interface import AIChat

chat = AIChat()
response, metadata = chat.chat("Explain machine learning")
print(response)
```

### Task 2: Multi-Turn Conversation
```python
chat = AIChat()

resp1, _ = chat.chat("What is Python?")
print(resp1)

resp2, _ = chat.chat("How is it used in data science?")  # Remembers context!
print(resp2)
```

### Task 3: Use Documents (RAG)
```python
chat = AIChat(enable_rag=True)
chat.load_document("research_paper.pdf")
chat.load_document("notes.txt")

response, data = chat.chat("What does the document say about X?")
print(f"Documents searched: {data['documents_retrieved']}")
```

### Task 4: Check Costs
```python
chat = AIChat()
# ... after some queries ...
stats = chat.get_statistics()
print(f"Total API tokens: {stats['conversation']['api_total_tokens']}")
# Estimate: 1M tokens ≈ $0.50-2.00 depending on model
```

### Task 5: Save Conversation
```python
chat = AIChat()
# ... after conversation ...
export = chat.export_conversation()
with open("conversation.txt", "w") as f:
    f.write(export)
```

---

## ⚙️ Configuration Tuning

### Dial Down Costs
```python
# Modify config.py
MAX_HISTORY_MESSAGES = 5      # From 20
MODEL = "gpt-3.5-turbo"       # From gpt-4o-mini
TOP_K_RETRIEVAL = 1           # From 3
MAX_TOKENS = 1000             # From 2000
```

### Improve Quality
```python
# Modify config.py
MODEL = "gpt-4o"              # Best model
TEMPERATURE = 0.9             # More creative
MAX_TOKENS = 4000             # Longer responses
TOP_K_RETRIEVAL = 5           # More documents
```

---

## 🔍 Understanding Output

### Chat Response
```python
response, metadata = chat.chat(prompt)

# metadata contains:
{
    'success': True,
    'tokens': {
        'input': 150,      # Tokens in your prompt
        'output': 200,     # Tokens in response
        'total': 350       # Total API cost
    },
    'rag_used': True,      # Were documents used?
    'documents_retrieved': 2  # How many?
}
```

### Statistics
```python
stats = chat.get_statistics()

{
    'conversation': {
        'total_messages': 5,
        'user_messages': 3,
        'assistant_messages': 2,
        'total_tokens_in_history': 1200,
        'api_tokens_used': 3500
    },
    'model': {
        'model': 'gpt-4o-mini',
        'temperature': 0.7,
        'total_api_calls': 3,
        'avg_tokens_per_call': 1166
    },
    'rag': {
        'documents_loaded': 2,
        'documents': [...]
    }
}
```

---

## 🐛 Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| "No API key" | Add OPENAI_API_KEY to .env |
| High costs | Set TEMPERATURE=0.5, MAX_TOKENS=1000 |
| Slow responses | Use gpt-3.5-turbo instead |
| Documents not helping | Check TOP_K_RETRIEVAL and CHUNK_SIZE |
| Conversation lost context | Keep MAX_HISTORY_MESSAGES high |
| "Rate limit" | Wait 60 seconds, upgrade API plan |

---

## 📊 Cost Calculator

Using `gpt-4o-mini` (2024 rates):

| Scenario | Tokens | Cost |
|----------|--------|------|
| Simple Q&A | 200 | $0.0001 |
| Multi-turn (5 turns) | 1,000 | $0.0004 |
| With document | 3,000 | $0.0012 |
| Heavy session (100 messages) | 50,000 | $0.02 |

**Budget calculator**:
- $1 → ~10,000 tokens → ~50 multi-turn conversations
- $10 → ~100,000 tokens → ~500 conversations
- $100 → ~1,000,000 tokens → ~5,000 conversations

---

## 📚 File Descriptions

| File | Purpose | Size |
|------|---------|------|
| `config.py` | All settings in one place | 50 lines |
| `utils.py` | Text + file utilities | 130 lines |
| `rag_processor.py` | Document retrieval | 200 lines |
| `chat_history.py` | Conversation memory | 150 lines |
| `openai_integration.py` | API wrapper | 180 lines |
| `chat_interface.py` | Main system | 120 lines |
| `example.py` | Usage example | 150 lines |
| `ai_chat_demo.ipynb` | Tutorial notebook | 40+ cells |

**Total**: ~1200 lines of production code

---

## 🎯 Learning Path

1. **Beginner**: Read `example.py`, understand basic chat
2. **Intermediate**: Preview `ai_chat_demo.ipynb`, try different configs
3. **Advanced**: Study `rag_processor.py` and `chat_history.py`
4. **Expert**: Modify components, add custom features

---

## 🔗 External Links

- [OpenAI API Docs](https://platform.openai.com/docs)
- [Token Pricing](https://openai.com/pricing)
- [API Models](https://platform.openai.com/docs/models)

---

## 💡 Pro Tips

1. **Always set temperature = 0.5 for factual tasks** (more consistent)
2. **Use gpt-4o-mini for production** (fast + cheap + good quality)
3. **Monitor token usage weekly** (catch runaway costs early)
4. **Cache repeated queries** (save 90% on repeat questions)
5. **Export important conversations** (compliance/audit)
6. **Test with small models first** (faster feedback loop)
7. **Keep system prompt short** (saves tokens)
8. **Use RAG for facts** (reduces hallucinations)

---

## ✨ Feature Checklist

- ✅ Chat history with context windowing
- ✅ RAG pipeline for document retrieval
- ✅ File support (TXT, MD, JSON, CSV, PDF)
- ✅ Token tracking for cost awareness
- ✅ Multi-model support
- ✅ Conversation statistics
- ✅ Export functionality
- ✅ Error handling
- ✅ Configuration management
- ✅ Production-ready code

---

**Last Updated**: March 31, 2026 | Version 1.0
