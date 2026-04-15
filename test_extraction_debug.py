#!/usr/bin/env python3
"""
Debug script to test file extraction for all formats.
"""

from utils import extract_text_from_file
import os
import tempfile

# Test various file types to see what happens
test_files = {
    '.txt': 'Hello World\nThis is a test file.',
    '.md': '# Markdown\n\nThis is markdown content.',
    '.json': '{"key": "value", "number": 42}',
    '.csv': 'Name,Age\nJohn,30\nJane,25',
}

print("=" * 60)
print("Testing File Format Extraction")
print("=" * 60)

for ext, content in test_files.items():
    print(f"\nTesting {ext} format:")
    
    # Create temp file
    fd, tmp_path = tempfile.mkstemp(suffix=ext)
    os.close(fd)
    
    try:
        # Write content
        with open(tmp_path, 'w' if ext != '.json' else 'w') as f:
            f.write(content)
        
        # Extract
        result = extract_text_from_file(tmp_path)
        
        if result.startswith('[') and result.endswith(']'):
            print(f"  ✗ Error: {result}")
        else:
            print(f"  ✓ Success: {len(result)} chars extracted")
            print(f"  Preview: {result[:100]}")
    except Exception as e:
        print(f"  ✗ Exception: {str(e)}")
    finally:
        try:
            os.remove(tmp_path)
        except:
            pass

print("\n" + "=" * 60)
print("Debug complete")
