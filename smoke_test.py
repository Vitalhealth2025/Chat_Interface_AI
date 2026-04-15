#!/usr/bin/env python3
"""
Smoke Test for AI Chat Interface
Quick verification that all components are working without expensive API calls.
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test that all modules can be imported."""
    print("🔍 Testing imports...")
    try:
        from config import CONFIG
        from utils import split_text_into_chunks, extract_text_from_file, calculate_token_estimate
        from rag_processor import RAGProcessor, SimpleEmbedding
        from chat_history import ChatHistory
        from openai_integration import OpenAIChat
        from chat_interface import AIChat
        print("✅ All modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration loading."""
    print("🔍 Testing configuration...")
    try:
        from config import CONFIG
        required_keys = ['model', 'temperature', 'max_tokens', 'chunk_size']
        for key in required_keys:
            if key not in CONFIG:
                print(f"❌ Missing config key: {key}")
                return False
        print(f"✅ Configuration loaded: {CONFIG['model']} at {CONFIG['temperature']} temp")
        return True
    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False

def test_utils():
    """Test utility functions."""
    print("🔍 Testing utilities...")
    try:
        from utils import split_text_into_chunks, calculate_token_estimate

        # Test text chunking
        test_text = "This is a test document. It has multiple sentences. Each sentence should be handled properly."
        chunks = split_text_into_chunks(test_text, chunk_size=50, overlap=10)
        if len(chunks) < 1:
            print("❌ Text chunking failed")
            return False

        # Test token estimation
        tokens = calculate_token_estimate(test_text)
        if tokens <= 0:
            print("❌ Token estimation failed")
            return False

        print(f"✅ Utilities working: {len(chunks)} chunks, ~{tokens} tokens")
        return True
    except Exception as e:
        print(f"❌ Utils test failed: {e}")
        return False

def test_rag():
    """Test RAG system without API calls."""
    print("🔍 Testing RAG system...")
    try:
        from rag_processor import RAGProcessor

        rag = RAGProcessor()

        # Test document addition
        test_content = "This is a test document about artificial intelligence and machine learning."
        # We need to create a temporary file for testing
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(test_content)
            temp_file = f.name

        try:
            doc = rag.add_document(temp_file)
            if not doc:
                print("❌ Document addition failed")
                return False
        finally:
            os.unlink(temp_file)

        # Test retrieval
        query = "artificial intelligence"
        chunks = rag.retrieve_relevant_chunks(query)
        if len(chunks) == 0:
            print("❌ Retrieval failed")
            return False

        print(f"✅ RAG working: {len(rag.documents)} docs, retrieved {len(chunks)} chunks")
        return True
    except Exception as e:
        print(f"❌ RAG test failed: {e}")
        return False

def test_chat_history():
    """Test chat history management."""
    print("🔍 Testing chat history...")
    try:
        from chat_history import ChatHistory

        history = ChatHistory()

        # Test message addition
        history.add_message('user', 'Hello')
        history.add_message('assistant', 'Hi there')

        if len(history.messages) != 2:
            print("❌ Message addition failed")
            return False

        # Test context retrieval
        context = history.get_conversation_context()
        if len(context) != 2:
            print("❌ Context retrieval failed")
            return False

        # Test statistics
        stats = history.get_statistics()
        if stats['total_messages'] != 2:
            print("❌ Statistics failed")
            return False

        print(f"✅ Chat history working: {stats['total_messages']} messages")
        return True
    except Exception as e:
        print(f"❌ Chat history test failed: {e}")
        return False

def test_file_processing():
    """Test file processing capabilities."""
    print("🔍 Testing file processing...")
    try:
        from utils import extract_text_from_file

        # Test with sample files
        sample_files = ['sample_document.txt', 'sample_data.md']
        processed_count = 0

        for filename in sample_files:
            if os.path.exists(filename):
                content = extract_text_from_file(filename)
                if content and len(content) > 0:
                    processed_count += 1
                else:
                    print(f"❌ Failed to process {filename}")
                    return False

        if processed_count == 0:
            print("⚠️  No sample files found (optional)")
            return True  # Not a failure, just no files

        print(f"✅ File processing working: {processed_count} files processed")
        return True
    except Exception as e:
        print(f"❌ File processing test failed: {e}")
        return False

def test_api_key():
    """Test API key configuration."""
    print("🔍 Testing API key configuration...")
    try:
        load_dotenv()
        api_key = os.getenv('OPENAI_API_KEY')

        if not api_key:
            print("❌ No API key found in environment")
            return False

        if api_key == 'sk-your-api-key-here':
            print("❌ API key is still placeholder value")
            return False

        # Don't print the actual key for security
        print("✅ API key configured (hidden for security)")
        return True
    except Exception as e:
        print(f"❌ API key test failed: {e}")
        return False

def test_openai_integration():
    """Test OpenAI integration setup (without API calls)."""
    print("🔍 Testing OpenAI integration setup...")
    try:
        from openai_integration import OpenAIChat

        # Test initialization without API call
        chat = OpenAIChat()
        info = chat.get_model_info()

        if 'model' not in info:
            print("❌ OpenAI integration failed")
            return False

        print(f"✅ OpenAI integration ready: {info['model']}")
        return True
    except Exception as e:
        print(f"❌ OpenAI integration test failed: {e}")
        return False

def test_full_integration():
    """Test full AIChat integration."""
    print("🔍 Testing full integration...")
    try:
        from chat_interface import AIChat

        # Initialize without API calls
        chat = AIChat()

        # Test document loading
        if os.path.exists('sample_document.txt'):
            result = chat.load_document('sample_document.txt')
            if result:
                print("✅ Document loading working")
            else:
                print("❌ Document loading failed")

        # Test statistics
        stats = chat.get_statistics()
        if 'conversation' in stats and 'model' in stats:
            print("✅ Full integration working")
            return True
        else:
            print("❌ Full integration failed")
            return False

    except Exception as e:
        print(f"❌ Full integration test failed: {e}")
        return False

def main():
    """Run all smoke tests."""
    print("=" * 60)
    print("🚀 AI CHAT INTERFACE - SMOKE TEST")
    print("=" * 60)
    print()

    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Utilities", test_utils),
        ("RAG System", test_rag),
        ("Chat History", test_chat_history),
        ("File Processing", test_file_processing),
        ("API Key", test_api_key),
        ("OpenAI Integration", test_openai_integration),
        ("Full Integration", test_full_integration),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            print()
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            print()

    print("=" * 60)
    print(f"SMOKE TEST RESULTS: {passed}/{total} tests passed")
    print("=" * 60)

    if passed == total:
        print("🎉 ALL TESTS PASSED! The system is ready to use.")
        print()
        print("Next steps:")
        print("1. Run 'python example.py' for full demo")
        print("2. Open 'ai_chat_demo.ipynb' for interactive tutorial")
        print("3. Use 'from chat_interface import AIChat; chat = AIChat()' in your code")
    else:
        print(f"⚠️  {total - passed} tests failed. Check the errors above.")
        print("Common fixes:")
        print("- Install dependencies: pip install -r requirements.txt")
        print("- Set API key in .env file")
        print("- Check file permissions")

    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)