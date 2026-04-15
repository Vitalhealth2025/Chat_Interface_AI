#!/usr/bin/env python3
"""Test binary file extraction"""

from utils import extract_text_from_file
import tempfile, os

# Create a fake binary file
fd, tmp = tempfile.mkstemp(suffix='.bin')
os.write(fd, b'\x89PNG\x00\x01\x02\x03' * 100)
os.close(fd)

try:
    result = extract_text_from_file(tmp)
    print(f'Binary file result: {result[:150]}')
    print(f'Is error message: {result.startswith("[")}')
    print(f'Total length: {len(result)}')
finally:
    try:
        os.remove(tmp)
    except:
        pass
