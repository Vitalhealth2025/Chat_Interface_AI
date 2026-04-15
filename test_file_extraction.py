import os
import tempfile
from utils import extract_text_from_file

print("=== Testing File Extraction with Various Formats ===\n")

# Test 1: Text file (UTF-8)
print("Test 1: UTF-8 Text File")
with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
    f.write("This is a test text file with UTF-8 encoding.\nLine 2 content here.")
    txt_path = f.name

result = extract_text_from_file(txt_path)
print(f"  Result: {result[:60]}...")
os.remove(txt_path)

# Test 2: JSON file
print("\nTest 2: JSON File")
with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
    f.write('{"name":"test", "version":"1.0"}')
    json_path = f.name

result = extract_text_from_file(json_path)
print(f"  Result: {result[:60]}...")
os.remove(json_path)

# Test 3: CSV file
print("\nTest 3: CSV File")
with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
    f.write("Name,Age,City\nAlice,30,NYC\nBob,25,LA")
    csv_path = f.name

result = extract_text_from_file(csv_path)
print(f"  Result: {result[:60]}...")
os.remove(csv_path)

# Test 4: Binary-like file (will be read as latin-1)
print("\nTest 4: Unknown Binary File")
with tempfile.NamedTemporaryFile(mode='wb', suffix='.bin', delete=False) as f:
    f.write(b"Binary content that might not decode properly")
    bin_path = f.name

result = extract_text_from_file(bin_path)
print(f"  Result: {result[:80] if not result.startswith('[') else result[:60]}...")
os.remove(bin_path)

# Test 5: Empty file
print("\nTest 5: Empty File")
with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
    empty_path = f.name

result = extract_text_from_file(empty_path)
print(f"  Result: {result if result else 'Empty string (expected)'}")
os.remove(empty_path)

print("\n✓ File extraction tests completed")
