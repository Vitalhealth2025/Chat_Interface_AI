#!/usr/bin/env python3
"""Test improved .doc extraction with multiple methods"""

from utils import extract_text_from_file
import tempfile
import os

print("=" * 70)
print("TESTING IMPROVED .DOC EXTRACTION")
print("=" * 70)

# Test 1: Real text-based .doc simulation (like a converted Word to .doc)
print("\n1. Testing text-containing .doc file:")
fd, tmp = tempfile.mkstemp(suffix='.doc')
os.write(fd, b'This is a Word document.\nWith multiple lines.\nContaining important information.')
os.close(fd)

try:
    result = extract_text_from_file(tmp)
    if not result.startswith('['):
        print(f"   ✓ Success: Extracted {len(result)} chars")
        print(f"   Content: {result[:100]}")
    else:
        print(f"   Status: {result}")
finally:
    os.remove(tmp)

# Test 2: Binary-like .doc (simulating real Office 97 format with some text)
print("\n2. Testing binary .doc file (Office 97 format simulation):")
fd, tmp = tempfile.mkstemp(suffix='.doc')
# Mix of binary data with text
os.write(fd, b'\xd0\xcf\x11\xe0' + b'Key Information' + b'\x00' * 50 + b'More text content here')
os.close(fd)

try:
    result = extract_text_from_file(tmp)
    if result.startswith('['):
        print(f"   Status: {result[:80]}...")
    else:
        print(f"   ✓ Extracted {len(result)} chars")
        print(f"   Found text: {result[:100]}")
finally:
    os.remove(tmp)

# Test 3: Empty .doc
print("\n3. Testing empty .doc file:")
fd, tmp = tempfile.mkstemp(suffix='.doc')
os.close(fd)

try:
    result = extract_text_from_file(tmp)
    print(f"   Result: {result}")
finally:
    os.remove(tmp)

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)
