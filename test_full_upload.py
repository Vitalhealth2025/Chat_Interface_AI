#!/usr/bin/env python3
"""Test full upload flow"""

import tempfile
import os
from utils import extract_text_from_file, clean_text, split_text_into_chunks
from rag_processor import RAGProcessor

# Test with various files
test_files = {
    '.txt': 'This is a sample document with multiple paragraphs.\n\nThis is the second paragraph with more content.',
    '.doc': 'NOT A REAL DOC FILE - just testing',  # Will fail extraction
    '.json': '{"title": "Test", "content": "A sample document"}',
}

print("=" * 70)
print("COMPREHENSIVE UPLOAD & RAG TEST")
print("=" * 70)

for ext, content in test_files.items():
    print(f"\n\nTesting {ext} file:")
    print("-" * 70)
    
    # Create temp file
    fd, tmp_path = tempfile.mkstemp(suffix=ext)
    os.close(fd)
    
    try:
        # Write content
        with open(tmp_path, 'wb') as f:
            if isinstance(content, str):
                f.write(content.encode('utf-8'))
            else:
                f.write(content)
        
        # Step 1: Extract text
        print(f"1. Extracting text from {ext}...")
        raw_text = extract_text_from_file(tmp_path)
        
        if raw_text.startswith('[') and raw_text.endswith(']'):
            print(f"   ERROR: {raw_text}")
            continue
        
        print(f"   ✓ Extracted {len(raw_text)} chars")
        print(f"   Preview: {raw_text[:100]}")
        
        # Step 2: Clean text
        print(f"\n2. Cleaning text...")
        cleaned_text = clean_text(raw_text)
        print(f"   ✓ Cleaned to {len(cleaned_text)} chars")
        
        # Step 3: Check if meaningful
        print(f"\n3. Checking if content is meaningful...")
        if len(cleaned_text.strip()) < 10:
            print(f"   ✗ FAIL: Content too short ({len(cleaned_text.strip())} chars)")
            continue
        print(f"   ✓ Content OK - {len(cleaned_text.strip())} chars")
        
        # Step 4: Chunk it
        print(f"\n4. Chunking text...")
        chunks = split_text_into_chunks(cleaned_text, 500, 100)
        print(f"   ✓ Created {len(chunks)} chunks")
        
        # Step 5: Add to RAG
        print(f"\n5. Adding to RAG processor...")
        rag = RAGProcessor()
        result = rag.add_document(tmp_path)
        
        if result:
            print(f"   ✓ SUCCESS: Document loaded into RAG")
            print(f"   Metadata: {result}")
        else:
            print(f"   ✗ FAIL: Could not add to RAG")
        
    except Exception as e:
        print(f"   ✗ EXCEPTION: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            os.remove(tmp_path)
        except:
            pass

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)
