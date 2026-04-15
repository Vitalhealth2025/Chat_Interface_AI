# Getting Started Guide

## 📖 This Guide Covers

- ✅ Installation from scratch
- ✅ API key setup
- ✅ First successful run
- ✅ Understanding the output
- ✅ Common questions

**Estimated Time**: 10-15 minutes

---

## Step 1: Get Your OpenAI API Key

### 1a. Create OpenAI Account
1. Go to https://platform.openai.com/signup
2. Sign up with email or Google/GitHub account
3. Verify your email

### 1b. Get API Key
1. Navigate to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy it immediately (you won't see it again!)
4. Store it safely (use in .env file, never in code)

### 1c. Add Credit/Billing
1. Go to Billing section
2. Add payment method
3. Set usage limits (optional but recommended)

**Cost Note**: gpt-4o-mini is very affordable. $5 buys ~10,000 messages.

---

## Step 2: Install Python & Dependencies

### 2a. Check Python Installation
Open PowerShell or Command Prompt:
```powershell
python --version
```

Should show Python 3.9 or higher. If not, install from python.org

### 2b. Install Required Packages
Navigate to project folder:
```powershell
cd "c:\Users\Julianne Scott\Documents\AI\Data Engineering\Chat_Interface_AI"
pip install -r requirements.txt
```

**What gets installed**:
- `openai>=1.0.0` - Official OpenAI package
- `python-dotenv>=1.0.0` - Load environment variables
- `PyPDF2>=3.0.0` - Read PDF files (optional)

---

## Step 3: Configure Your API Key

### 3a. Create .env File
In the project folder, create a file named `.env`:

**Option 1: Copy from template**
```
copy .env.example .env
```

Then edit `.env` and replace:
```
OPENAI_API_KEY=sk-your-api-key-from-openai-platform
```

**Option 2: Create manually**
1. Right-click in folder → New → Text Document
2. Name it `.env` (not `.env.txt`!)
3. Edit and add your key

### 3b. Verify Setup
```powershell
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✓ Key found!' if os.getenv('OPENAI_API_KEY') else '✗ Key not found')"
```

Should print: `✓ Key found!`

---

## Step 4: Run Your First Chat

### 4a. Interactive Example
```powershell
python example.py
```

You'll see:
1. Chat interface initializes
2. System loads documents (if found)
3. Runs example questions
4. Shows statistics
5. Enters interactive mode (type questions, type 'exit' to quit)

### 4b. What To Expect
- First run takes 1-2 seconds (API latency)
- Each subsequent response: 0.5-1 second
- Shows token usage and costs
- Maintains conversation history automatically

### 4c: Troubleshooting First Run

| Issue | Solution |
|-------|----------|
| Module not found | Run `pip install -r requirements.txt` |
| API key error | Check .env file has correct key |
| Timeout | Check internet connection |
| "Rate limited" | Wait 60 seconds, retry |

---

## Step 5: Use in Your Own Code

### 5a. Simple Question
```python
from chat_interface import AIChat

# Initialize (loads API key from .env automatically)
chat = AIChat()

# Ask a question
response, metadata = chat.chat("What is machine learning?")

# Print response
print(response)

# Check costs
print(f"Tokens used: {metadata['tokens']['total']}")
```

Save as `my_chat.py` and run:
```powershell
python my_chat.py
```

### 5b. Multi-Turn Conversation
```python
from chat_interface import AIChat

chat = AIChat()

# Turn 1
print("Q: What is Python?")
resp1, _ = chat.chat("What is Python?")
print(f"A: {resp1}\n")

# Turn 2 - system remembers Turn 1!
print("Q: How is it used in data science?")
resp2, _ = chat.chat("How is it used in data science?")
print(f"A: {resp2}\n")

# View what the system remembers
stats = chat.get_statistics()
print(f"Messages in memory: {stats['conversation']['total_messages']}")
```

### 5c: Load Documents (RAG)
```python
from chat_interface import AIChat

# Enable RAG
chat = AIChat(enable_rag=True)

# Load documents
chat.load_document("research.pdf")
chat.load_document("notes.txt")

# Ask questions - system will search documents
response, metadata = chat.chat("What are the main findings?")
print(response)
print(f"Documents used: {metadata['documents_retrieved']}")
```

### 5d: Export Conversation
```python
from chat_interface import AIChat

chat = AIChat()

# Have a conversation
chat.chat("What is AI?")
chat.chat("How does it work?")
chat.chat("What are applications?")

# Export
export_text = chat.export_conversation()
with open("my_chat.txt", "w") as f:
    f.write(export_text)

print("✓ Conversation saved to my_chat.txt")
```

---

## Step 6: Learn More

### 6a: Interactive Notebook
```powershell
jupyter notebook ai_chat_demo.ipynb
```

Shows step-by-step how each component works.

### 6b: Read Documentation

| File | Contains |
|------|----------|
| [README.md](README.md) | Main project guide |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | Command quick reference |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How components work together |
| [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | Technical details |

### 6c: Try Different Models
```python
from chat_interface import AIChat

chat = AIChat()

# Switch model
chat.set_model("gpt-3.5-turbo")  # Faster, cheaper

# Or set temperature (creativity)
chat.set_temperature(0.5)  # More focused
```

---

## Understanding Your First Chat

### What You See
```
================================================================================
AI CHAT INTERFACE - EXAMPLE USAGE
================================================================================

1. Initializing chat interface...
✓ Chat interface ready!

2. Loading documents...
ℹ No sample documents found (optional)

3. Running example conversations...

[EXAMPLE 1] Simple Query
User: What is the importance of data engineering in AI?
Assistant: [Long response about data engineering...]
Tokens used: 287
```

### What's Happening

| Step | What Happens |
|------|-------------|
| Initialization | Loads OpenAI API key, creates chat system |
| Document Loading | Reads files if present, prepares for Q&A |
| First Question | Your question sent to OpenAI, response received |
| Token Counting | API tells us how many tokens were used (cost) |
| Multi-turn | System remembers previous messages automatically |
| Statistics | Shows cost, history size, and performance metrics |

### Cost Breakdown
```
Tokens used: 287
├─ Input tokens: ~150 (your question + system context)
├─ Output tokens: ~137 (the response)
└─ Cost: ~$0.0001 (less than 1/10 of a cent!)
```

---

## Common Questions

### Q: How much will this cost?
**A**: Very little! At current OpenAI rates:
- Typical chat turn: $0.0001-0.0003
- 100 conversations: ~$0.01-0.03
- Monthly budget ($5): ~5,000-10,000 messages

### Q: What if I hit rate limits?
**A**: 
1. Wait 60 seconds
2. Upgrade your API plan for higher limits
3. Implement batching in your code

### Q: Can I use this with my own documents?
**A**: Yes! Call `chat.load_document("file.pdf")`. Supports TXT, PDF, MD, JSON, CSV.

### Q: How do I keep my API key secret?
**A**: 
1. Use `.env` file (never commit to git)
2. Add `.env` to `.gitignore`
3. Never print or log the key

### Q: Can I use a different AI model?
**A**: Yes! Edit `config.py` and change `DEFAULT_MODEL` or call `chat.set_model("gpt-4o")`.

### Q: Will this remember conversations after I close?
**A**: No, memory is lost when program closes. To save, use `chat.export_conversation()`.

### Q: How long can conversations be?
**A**: System automatically keeps recent messages (~8000 tokens default). Older messages are removed to make room.

### Q: Can multiple people use this?
**A**: This version is single-user. For multi-user, add session management (future upgrade).

### Q: What if documents don't help?
**A**: 
1. Check documents are actually loaded: `chat.list_documents()`
2. Try different queries - exact matches work better
3. Increase `TOP_K_RETRIEVAL` in `config.py`
4. Try better embeddings later

### Q: How do I debug if something goes wrong?
**A**:
```python
chat = AIChat()
response, metadata = chat.chat("test")

# Check for errors
if not metadata['success']:
    print(f"Error: {metadata.get('error')}")
    
# Check what was used
print(f"RAG used: {metadata['rag_used']}")
print(f"Documents: {metadata['documents_retrieved']}")
print(f"Tokens: {metadata['tokens']}")
```

---

## Next Steps

### After You've Run the Example

1. **Explore the Code** (pick one)
   - Read [config.py](config.py) to understand settings
   - Read [chat_interface.py](chat_interface.py) for main logic
   - Read [rag_processor.py](rag_processor.py) for document search

2. **Try Your Own Documents**
   ```python
   chat = AIChat(enable_rag=True)
   chat.load_document("my_important_document.pdf")
   response, _ = chat.chat("Summarize the key points")
   print(response)
   ```

3. **Build Something**
   - FAQ chatbot with your docs
   - Document Q&A system
   - Research assistant
   - Code documentation helper

4. **Monitor Costs**
   ```python
   stats = chat.get_statistics()
   print(stats['conversation']['api_total_tokens'])
   # If high, lower max_tokens or reduce history
   ```

5. **Level Up** (when ready)
   - Add streaming for real-time output
   - Implement caching for repeated questions
   - Use OpenAI embeddings for better retrieval
   - Add a vector database for scale

---

## Getting Help

### Error Messages

**"No API key provided"**
→ Check `.env` file exists with your key

**"Module not found"**
→ Run `pip install -r requirements.txt`

**"Rate limit exceeded"**
→ Wait 60 seconds, upgrade your plan

**"Timeout"**
→ Check internet, try again

### Resources

- [OpenAI API Docs](https://platform.openai.com/docs)
- [Python Documentation](https://docs.python.org/3)
- [Project README](README.md)
- [Architecture Guide](ARCHITECTURE.md)

---

## Success Checklist

By now you should have:

- ✅ Python 3.9+ installed
- ✅ OpenAI API key (in .env file)
- ✅ Dependencies installed (`pip install -r requirements.txt`)
- ✅ Run `python example.py` successfully
- ✅ Seen the chat interface working
- ✅ Understood the output (tokens, cost, history)

**You're ready to build!** 🚀

---

## Your First Custom Project (5 Minutes)

Create `document_qa.py`:
```python
from chat_interface import AIChat

# Your custom document Q&A
chat = AIChat(enable_rag=True)

# Load YOUR document
chat.load_document("your_document.pdf")

# Ask questions
while True:
    question = input("💬 Ask a question (or 'quit' to exit): ")
    if question.lower() == 'quit':
        break
    
    response, data = chat.chat(question)
    print(f"📚 {response}\n")

print("✓ Done!")
```

Run it:
```powershell
python document_qa.py
```

**Congratulations!** You now have a working document Q&A system. 🎉

---

Last Updated: March 31, 2026 | Version 1.0
