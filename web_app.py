from flask import Flask, request, jsonify, render_template_string
from chat_interface import AIChat

app = Flask(__name__)
chat = AIChat()

HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Chat Interface</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #FFFDE7; color: #333; overflow-x: hidden; }
    .app { display: flex; min-height: 100vh; }
    .sidebar { width: 320px; background: linear-gradient(180deg, #FFF9C4 0%, #C8E6C9 100%); border-right: 1px solid #BDBDBD; display: flex; flex-direction: column; box-shadow: 2px 0 8px rgba(0,0,0,0.1); }
    .sidebar-header { padding: 20px; border-bottom: 1px solid #A5D6A7; }
    .logo { font-size: 1.5rem; font-weight: 600; color: #2E7D32; }
    .new-chat-btn { width: 100%; padding: 12px; margin: 16px 0; background: #4CAF50; color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: 500; transition: background 0.2s; }
    .new-chat-btn:hover { background: #388E3C; }
    .sidebar-section { padding: 16px; border-bottom: 1px solid #A5D6A7; }
    .sidebar-section h2 { font-size: 1rem; margin-bottom: 12px; color: #2E7D32; }
    .sidebar-section label { display: block; margin-bottom: 8px; font-weight: 500; }
    .sidebar-section input, .sidebar-section select, .sidebar-section button { width: 100%; margin-bottom: 10px; padding: 10px 12px; border-radius: 8px; border: 1px solid #BDBDBD; background: white; }
    .sidebar-section button { background: #4CAF50; color: white; border: none; cursor: pointer; transition: background 0.2s; }
    .sidebar-section button:hover { background: #388E3C; }
    .sidebar-list { max-height: 240px; overflow-y: auto; }
    .sidebar-list-item { margin-bottom: 10px; padding: 10px; background: rgba(255,255,255,0.8); border-radius: 8px; display: flex; justify-content: space-between; align-items: center; }
    .sidebar-list-item button { flex: none; padding: 6px 10px; font-size: 0.85rem; }
    .main { flex: 1; display: flex; flex-direction: column; }
    .header { padding: 16px 24px; border-bottom: 1px solid #E0E0E0; background: #FFF; box-shadow: 0 2px 4px rgba(0,0,0,0.05); display: flex; justify-content: space-between; align-items: center; }
    .header-title { font-size: 1.25rem; font-weight: 600; color: #2E7D32; }
    .chat-area { flex: 1; overflow-y: auto; padding: 24px; background: #FFFDE7; }
    .message { margin-bottom: 16px; display: flex; animation: fadeIn 0.3s ease-in; }
    .message.user { justify-content: flex-end; }
    .message.bot { justify-content: flex-start; }
    .bubble { max-width: 70%; padding: 12px 16px; border-radius: 18px; font-size: 0.95rem; line-height: 1.4; white-space: pre-wrap; }
    .bubble.user { background: #C8E6C9; color: #1B5E20; align-self: flex-end; }
    .bubble.bot { background: #FFF; color: #333; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    .input-area { padding: 16px 24px; background: #FFF; border-top: 1px solid #E0E0E0; display: flex; gap: 12px; align-items: flex-end; }
    .input { flex: 1; padding: 16px 20px; border: 1px solid #BDBDBD; border-radius: 12px; font-size: 1rem; outline: none; min-height: 100px; max-height: 300px; line-height: 1.5; resize: vertical; overflow-y: auto; font-family: 'Inter', sans-serif; }
    .send-btn { padding: 12px 20px; background: #4CAF50; color: white; border: none; border-radius: 24px; cursor: pointer; font-weight: 500; transition: background 0.2s; flex-shrink: 0; }
    .send-btn:hover { background: #388E3C; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
    @media (max-width: 1000px) { .app { flex-direction: column; } .sidebar { width: 100%; order: 2; } .main { order: 1; } }
  </style>
</head>
<body>
  <div class="app">
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="logo">🤖 AI Chat</div>
        <button class="new-chat-btn" onclick="newChat()">New Chat</button>
      </div>
      <div class="sidebar-section">
        <h2>Model Selection</h2>
        <label for="model-select">Current Model</label>
        <select id="model-select"></select>
        <button onclick="changeModel()">Switch Model</button>
      </div>
      <div class="sidebar-section">
        <h2>Recent Chats</h2>
        <div class="sidebar-list" id="chat-history">No chat history yet.</div>
      </div>
      <div class="sidebar-section">
        <h2>Attachments</h2>
        <input type="file" id="file-input" />
        <button onclick="uploadFile()">Upload File</button>
        <div class="sidebar-list" id="documents-list">Loading attachments...</div>
      </div>
      <div class="sidebar-section">
        <h2>Web Browsing</h2>
        <input id="browse-url" placeholder="Enter URL to browse" />
        <button onclick="browseUrl()">Browse URL</button>
      </div>
    </aside>
    <main class="main">
      <header class="header">
        <div>
          <div class="header-title">AI Assistant</div>
          <div style="font-size: 0.9rem; color:#555;">Current Date: <span id="current-date">Loading...</span></div>
        </div>
        <div style="text-align: right; font-size: 0.9rem; color:#555;">Model: <span id="current-model">Loading...</span></div>
      </header>
      <div class="chat-area" id="chatbox"></div>
      <div class="input-area">
        <textarea id="input" placeholder="Type your message..."></textarea>
        <button class="send-btn" id="send" onclick="sendMessage()">Send</button>
      </div>
    </main>
  </div>
  <script>
    const chatbox = document.getElementById('chatbox');
    const input = document.getElementById('input');
    const sendBtn = document.getElementById('send');
    const currentDateElem = document.getElementById('current-date');
    const currentModelElem = document.getElementById('current-model');
    const modelSelect = document.getElementById('model-select');
    const fileInput = document.getElementById('file-input');
    const documentsList = document.getElementById('documents-list');
    const chatHistory = document.getElementById('chat-history');

    let chatCount = 0;

    function appendMessage(role, text) {
      const messageDiv = document.createElement('div');
      messageDiv.className = `message ${role}`;
      const bubble = document.createElement('div');
      bubble.className = 'bubble';
      bubble.textContent = text;
      messageDiv.appendChild(bubble);
      chatbox.appendChild(messageDiv);
      chatbox.scrollTop = chatbox.scrollHeight;
    }

    async function sendMessage() {
      const message = input.value.trim();
      if (!message) return;
      appendMessage('user', message);
      input.value = '';

      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
      });
      const data = await res.json();
      if (data.success) {
        appendMessage('assistant', data.response);
        addToHistory(message);
      } else {
        appendMessage('assistant', 'Error: ' + (data.error || 'Unknown'));
      }
    }

    function addToHistory(message) {
      chatCount++;
      const item = document.createElement('div');
      item.className = 'sidebar-list-item';
      item.textContent = `Chat ${chatCount}: ${message.substring(0, 30)}...`;
      item.onclick = () => loadChat(chatCount);
      chatHistory.appendChild(item);
    }

    function newChat() {
      chatbox.innerHTML = '';
      input.value = '';
    }

    function loadChat(id) {
      console.log('Load chat', id);
    }

    async function refreshDate() {
      const r = await fetch('/api/date');
      const d = await r.json();
      currentDateElem.textContent = d.date || 'unknown';
    }

    async function loadModels() {
      const res = await fetch('/api/models');
      const data = await res.json();
      if (!data.success) return;
      currentModelElem.textContent = data.current_model || 'unknown';
      modelSelect.innerHTML = '';
      data.models.forEach(model => {
        const option = document.createElement('option');
        option.value = model;
        option.textContent = model;
        if (model === data.current_model) option.selected = true;
        modelSelect.appendChild(option);
      });
    }

    async function changeModel() {
      const selected = modelSelect.value;
      const res = await fetch('/api/model', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: selected })
      });
      const data = await res.json();
      if (data.success) {
        currentModelElem.textContent = data.model;
        appendMessage('assistant', `Model switched to ${data.model}`);
      } else {
        appendMessage('assistant', `Model switch failed: ${data.error}`);
      }
    }

    async function uploadFile() {
      const file = fileInput.files[0];
      if (!file) {
        alert('Please select a file');
        return;
      }
      const formData = new FormData();
      formData.append('file', file);
      const uploadRes = await fetch('/api/upload', { method: 'POST', body: formData });
      const uploadData = await uploadRes.json();
      if (uploadData.success) {
        appendMessage('assistant', `✓ File uploaded successfully: ${file.name}\n\nI can now see this document and will use it to answer your questions. Feel free to ask me anything about the content!`);
        refreshDocuments();
      } else {
        appendMessage('assistant', `File upload failed: ${uploadData.error}`);
      }
    }

    async function refreshDocuments() {
      const res = await fetch('/api/documents');
      const data = await res.json();
      if (!data.success) {
        documentsList.textContent = 'Unable to load attachments';
        return;
      }
      documentsList.innerHTML = '';
      if (!data.documents.length) {
        documentsList.textContent = 'No attachments loaded yet.';
        return;
      }
      data.documents.forEach(doc => {
        const item = document.createElement('div');
        item.className = 'sidebar-list-item';
        item.innerHTML = `<span>${doc.filename}</span><button onclick="viewDocument(${doc.id})">View</button>`;
        documentsList.appendChild(item);
      });
    }

    async function viewDocument(docId) {
      const res = await fetch(`/api/document/${docId}`);
      const data = await res.json();
      if (!data.success) {
        appendMessage('assistant', `Attachment view failed: ${data.error}`);
        return;
      }
      // Display full document content with better formatting
      const content = data.content || '';
      appendMessage('assistant', content);
    }

    async function browseUrl() {
      const url = document.getElementById('browse-url').value.trim();
      if (!url) {
        alert('Please enter a URL');
        return;
      }
      const res = await fetch('/api/browse', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      });
      const data = await res.json();
      if (data.success) {
        appendMessage('assistant', `Browsed URL ${url}:\n${data.summary.substring(0, 1200)}`);
        refreshDocuments();
      } else {
        appendMessage('assistant', `URL browse failed: ${data.error}`);
      }
    }

    sendBtn.addEventListener('click', sendMessage);
    input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });

    refreshDate();
    loadModels();
    refreshDocuments();
  </script>
</body>
</html>"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/chat', methods=['POST'])
def api_chat():
    payload = request.get_json() or {}
    message = payload.get('message', '').strip()
    if not message:
        return jsonify({'success': False, 'error': 'No message provided'})

    response_text, metadata = chat.chat(message)
    return jsonify({
        'success': metadata.get('success', False),
        'response': response_text,
        'metadata': metadata
    })

@app.route('/api/date', methods=['GET'])
def api_date():
    from datetime import datetime
    return jsonify({'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')})

@app.route('/api/upload', methods=['POST'])
def api_upload():
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file provided'})

    upload = request.files['file']
    if upload.filename == '':
        return jsonify({'success': False, 'error': 'Filename missing'})

    import tempfile, os
    # Create temp file with proper file extension
    file_ext = os.path.splitext(upload.filename)[1]
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=file_ext)
    
    try:
        # Close the file descriptor immediately to avoid Windows file lock issues
        os.close(tmp_fd)
        
        # Write file in binary mode to preserve content
        with open(tmp_path, 'wb') as f:
            upload.save(f)
        
        # Verify file was written and has content
        if not os.path.exists(tmp_path):
            return jsonify({'success': False, 'error': 'File write failed - file does not exist after upload'})
        
        file_size = os.path.getsize(tmp_path)
        if file_size == 0:
            return jsonify({'success': False, 'error': 'File is empty - no content could be written'})
        
        print(f"DEBUG: Attempting to load document: {upload.filename} (size: {file_size} bytes, ext: {file_ext})")
        
        # Load document
        result = chat.load_document(tmp_path)
        
        print(f"DEBUG: Load document result: {result}")
        
        # Clean up temp file
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
        
        if result:
            print(f"SUCCESS: Document loaded successfully")
            return jsonify({'success': True, 'document': result})
        
        extraction_error = getattr(chat, 'last_document_error', None)

        # Provide helpful error messages based on file type
        error_messages = {
            '.doc': 'Word (.doc) file could not be extracted. Try: (1) Converting to .docx in Microsoft Word and uploading, (2) Saving as PDF, or (3) Using a text file.',
            '.docx': 'Word (.docx) file could not be extracted. The file may be corrupted. Try: (1) Opening in Word and re-saving, (2) Converting to PDF, or (3) Uploading a different file.',
            '.pdf': 'PDF file could not be processed. It may be scanned or secured. Try: (1) Uploading a different PDF, (2) Converting to another format, or (3) Using OCR conversion.',
            '.xlsx': 'Excel file could not be read. Try: (1) Saving as CSV format, (2) Exporting to PDF, or (3) Using a simpler spreadsheet format.',
            '.xls': 'Excel file could not be read. Try: (1) Opening in Excel and saving as .xlsx, (2) Exporting to CSV, or (3) Using a different format.',
            '.ppt': 'PowerPoint file could not be processed. Try: (1) Saving as .pptx, (2) Exporting to PDF, or (3) Using a different format.',
            '.pptx': 'PowerPoint file could not be extracted. The file may be corrupted. Try: (1) Re-saving in PowerPoint, (2) Exporting to PDF, or (3) Uploading a different file.',
            '.odt': 'OpenDocument file could not be processed. Try: (1) Saving as .docx format, (2) Exporting to PDF, or (3) Using a different format.',
        }
        
        if extraction_error:
            error_msg = f"{error_messages.get(file_ext, f'File format {file_ext} could not be processed.')} Details: {extraction_error}"
        else:
            error_msg = error_messages.get(file_ext, f'File format {file_ext} could not be processed. Try uploading a PDF, Word document, Excel spreadsheet, PowerPoint file, or text file.')
        
        return jsonify({'success': False, 'error': error_msg})
    except Exception as e:
        print(f"ERROR during upload: {str(e)}")
        import traceback
        traceback.print_exc()
        # Clean up on error
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except:
                pass
        return jsonify({'success': False, 'error': f'Upload error: {str(e)}'})
    finally:
        # Clean up temp file if it still exists
        try:
            if 'tmp_path' in locals() and tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)
        except:
            pass

@app.route('/api/models', methods=['GET'])
def api_models():
    return jsonify({'success': True, 'models': chat.openai.list_available_models(), 'current_model': chat.openai.model})

@app.route('/api/model', methods=['POST'])
def api_model():
    payload = request.get_json() or {}
    model = payload.get('model', '').strip()
    if not model:
        return jsonify({'success': False, 'error': 'No model provided'})

    chat.set_model(model)
    return jsonify({'success': True, 'model': chat.openai.model})

@app.route('/api/documents', methods=['GET'])
def api_documents():
    return jsonify({'success': True, 'documents': chat.list_documents()})

@app.route('/api/document/<int:doc_id>', methods=['GET'])
def api_document(doc_id):
    content = chat.view_document(doc_id)
    if content is None:
        return jsonify({'success': False, 'error': 'Document not found'})
    return jsonify({'success': True, 'content': content})

@app.route('/api/browse', methods=['POST'])
def api_browse():
    payload = request.get_json() or {}
    url = payload.get('url', '').strip()
    if not url:
        return jsonify({'success': False, 'error': 'No URL provided'})

    summary, metadata = chat.browse_url(url)
    return jsonify({'success': metadata.get('success', False), 'summary': summary, 'metadata': metadata.get('metadata')})

@app.route('/api/load', methods=['POST'])
def api_load():
    payload = request.get_json() or {}
    file_path = payload.get('path', '').strip()
    if not file_path:
        return jsonify({'success': False, 'error': 'No path provided'})

    result = chat.load_document(file_path)
    return jsonify({'success': bool(result), 'document': result})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
