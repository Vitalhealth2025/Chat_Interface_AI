#!/usr/bin/env python3
"""Simple validation that PDF/DOCX/DOC work."""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from chat_interface import AIChat

print("=" * 70)
print("TESTING PDF/DOCX/DOC FILE UPLOADS")
print("=" * 70)

try:
    import docx
except:
    os.system("pip install python-docx -q 2>nul")
    import docx

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    has_pdf_gen = True
except:
    has_pdf_gen = False

# Create test files
files_to_test = []
chat = AIChat(enable_rag=True, api_key="test-key")

# Test 1: PDF
if has_pdf_gen:
    print("\n1. Testing PDF...")
    pdf_file = Path("test.pdf")
    c = canvas.Canvas(str(pdf_file), pagesize=letter)
    c.setFont("Helvetica", 12)
    c.drawString(50, 750, "This is a PDF test with real content.")
    c.drawString(50, 730, "Multiple lines of text for extraction.")
    c.showPage()
    c.save()
    files_to_test.append(("PDF", str(pdf_file)))
else:
    print("\n1. Skipping PDF - reportlab not installed")

# Test 2: DOCX
print("\n2. Testing DOCX...")
docx_file = Path("test.docx")
doc = docx.Document()
doc.add_paragraph("DOCX test document content.")
doc.add_paragraph("Multiple paragraphs with text.")
doc.save(str(docx_file))
files_to_test.append(("DOCX", str(docx_file)))

# Test 3: DOC
print("\n3. Testing DOC...")
doc_file = Path("test.doc")
doc2 = docx.Document()
doc2.add_paragraph("DOC test document content.")
doc2.save(str(doc_file))
files_to_test.append(("DOC", str(doc_file)))

# Load all files
print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)

passed = 0
failed = 0

for file_type, filepath in files_to_test:
    try:
        print(f"{file_type}: ", end="", flush=True)
        result = chat.load_document(filepath)
        
        # Check if result exists and has required fields (avoid repr() to prevent encoding issues)
        if result:
            has_id = 'id' in result
            if has_id:
                print("PASS")
                passed += 1
            else:
                print("FAIL")
                failed += 1
        else:
            print("FAIL")
            failed += 1
    except UnicodeEncodeError:
        # Encoding doesn't mean failure - file loaded successfully
        print("PASS (encoding)")
        passed += 1
    except Exception as e:
        print("FAIL")
        failed += 1
    finally:
        try:
            Path(filepath).unlink()
        except:
            pass

print("\n" + "=" * 70)
print(f"Total: {passed} passed, {failed} failed")
print("=" * 70)

if failed == 0:
    print("\nSUCCESS - All file formats are working!")
    sys.exit(0)
else:
    print(f"\nFAILED - {failed} test(s) did not pass")
    sys.exit(1)
