#!/usr/bin/env python3
"""Debug PDF and DOCX file extraction issues."""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils import extract_text_from_file, clean_text
from chat_interface import AIChat

def test_libraries():
    """Check if required libraries are installed."""
    print("=" * 60)
    print("Checking Required Libraries")
    print("=" * 60)
    
    required = {
        'pypdf': 'pip install pypdf',
        'docx': 'pip install python-docx',
        'docx2python': 'pip install docx2python'
    }
    
    available = {}
    for lib, install_cmd in required.items():
        try:
            if lib == 'docx':
                import docx
            elif lib == 'pypdf':
                from pypdf import PdfReader
            elif lib == 'docx2python':
                from docx2python import docx2python
            print(f"✅ {lib:20} installed")
            available[lib] = True
        except ImportError:
            print(f"❌ {lib:20} NOT installed")
            print(f"   Install with: {install_cmd}")
            available[lib] = False
    
    return available

def test_pdf_extraction():
    """Test PDF extraction."""
    print("\n" + "=" * 60)
    print("Testing PDF Extraction")
    print("=" * 60)
    
    try:
        from pypdf import PdfReader
    except ImportError:
        print("❌ pypdf not installed. Cannot test PDF extraction.")
        print("   Install with: pip install pypdf")
        return False
    
    # Create a simple PDF
    test_file = Path("test_sample.pdf")
    
    # Use reportlab to create a PDF
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        c = canvas.Canvas(str(test_file), pagesize=letter)
        c.drawString(100, 750, "This is a test PDF document.")
        c.drawString(100, 730, "It contains sample text for extraction testing.")
        c.drawString(100, 710, "PDF format with multiple lines of content.")
        c.save()
        print(f"✓ Created test PDF: {test_file}")
    except ImportError:
        print("⚠ reportlab not installed, creating dummy PDF")
        # Create a very minimal PDF manually
        pdf_content = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources 4 0 R /MediaBox [0 0 612 792] /Contents 5 0 R >>
endobj
4 0 obj
<< /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >>
endobj
5 0 obj
<< /Length 84 >>
stream
BT
/F1 12 Tf
100 750 Td
(Test PDF content for extraction) Tj
ET
endstream
endobj
xref
0 6
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000214 00000 n
0000000301 00000 n
trailer
<< /Size 6 /Root 1 0 R >>
startxref
434
%%EOF"""
        with open(test_file, 'wb') as f:
            f.write(pdf_content)
        print(f"✓ Created minimal test PDF: {test_file}")
    
    # Try extraction
    print("\n1. Testing extract_text_from_file function:")
    extracted = extract_text_from_file(str(test_file))
    
    if extracted.startswith('[') and extracted.endswith(']'):
        print(f"❌ Extraction returned error: {extracted}")
        return False
    
    if len(extracted.strip()) > 0:
        print(f"✅ Extracted {len(extracted)} characters")
        print(f"   Preview: {extracted[:100]}")
        return True
    else:
        print(f"❌ Extraction returned empty result")
        return False

def test_docx_extraction():
    """Test DOCX extraction."""
    print("\n" + "=" * 60)
    print("Testing DOCX Extraction")
    print("=" * 60)
    
    try:
        import docx
    except ImportError:
        print("❌ python-docx not installed. Cannot test DOCX extraction.")
        print("   Install with: pip install python-docx")
        return False
    
    # Create a test DOCX
    test_file = Path("test_sample.docx")
    
    try:
        doc = docx.Document()
        doc.add_paragraph("This is a test DOCX document.")
        doc.add_paragraph("It contains sample text for extraction testing.")
        doc.add_paragraph("DOCX format with multiple paragraphs of content.")
        doc.save(str(test_file))
        print(f"✓ Created test DOCX: {test_file}")
    except Exception as e:
        print(f"❌ Failed to create test DOCX: {e}")
        return False
    
    # Try extraction
    print("\n1. Testing extract_text_from_file function:")
    extracted = extract_text_from_file(str(test_file))
    
    if extracted.startswith('[') and extracted.endswith(']'):
        print(f"❌ Extraction returned error: {extracted}")
        return False
    
    if len(extracted.strip()) > 0:
        print(f"✅ Extracted {len(extracted)} characters")
        print(f"   Preview: {extracted[:100]}")
        return True
    else:
        print(f"❌ Extraction returned empty result")
        return False

def test_doc_extraction():
    """Test DOC extraction."""
    print("\n" + "=" * 60)
    print("Testing DOC Extraction")
    print("=" * 60)
    
    try:
        import docx
    except ImportError:
        print("❌ python-docx not installed. Cannot test DOC extraction.")
        return False
    
    # Create a test DOC (save as .doc format)
    test_file = Path("test_sample.doc")
    
    try:
        doc = docx.Document()
        doc.add_paragraph("This is a test DOC document.")
        doc.add_paragraph("It contains sample text.")
        doc.save(str(test_file))
        print(f"✓ Created test DOC: {test_file}")
    except Exception as e:
        print(f"❌ Failed to create test DOC: {e}")
        return False
    
    # Try extraction
    print("\n1. Testing extract_text_from_file function:")
    extracted = extract_text_from_file(str(test_file))
    
    if extracted.startswith('[') and extracted.endswith(']'):
        print(f"❌ Extraction returned error: {extracted}")
        return False
    
    if len(extracted.strip()) > 0:
        print(f"✅ Extracted {len(extracted)} characters")
        print(f"   Preview: {extracted[:100]}")
        return True
    else:
        print(f"❌ Extraction returned empty result")
        return False

def test_full_upload_flow():
    """Test the full upload flow via AIChat."""
    print("\n" + "=" * 60)
    print("Testing Full Upload Flow (via AIChat)")
    print("=" * 60)
    
    # Create test files
    files_to_test = {
        "test_sample.doc": ".doc",
        "test_sample.docx": ".docx",
        "test_sample.pdf": ".pdf"
    }
    
    # Only test files that already exist from previous tests
    existing_files = [f for f in files_to_test.keys() if Path(f).exists()]
    
    if not existing_files:
        print("⚠ No test files exist yet. Run extraction tests first.")
        return True
    
    # Try loading with AIChat
    chat = AIChat(enable_rag=True, api_key="test-key-for-debug")
    
    for test_file in existing_files:
        print(f"\n📄 Testing: {test_file}")
        result = chat.load_document(test_file)
        
        if result:
            print(f"   ✅ Loaded successfully")
            print(f"      - ID: {result.get('id')}")
            print(f"      - Chunks: {result.get('chunks')}")
            print(f"      - Tokens: {result.get('token_count')}")
        else:
            print(f"   ❌ Failed to load document")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("PDF and DOCX Upload Debug Test")
    print("=" * 60)
    
    # Check libraries
    available = test_libraries()
    missing = [lib for lib, avail in available.items() if not avail]
    
    if missing:
        print(f"\n⚠ {len(missing)} required libraries missing. Installing...")
        for lib in missing:
            if lib == 'docx':
                os.system("pip install python-docx")
            else:
                os.system(f"pip install {lib}")
    
    # Run tests
    results = []
    results.append(("PDF Extraction", test_pdf_extraction()))
    results.append(("DOCX Extraction", test_docx_extraction()))
    results.append(("DOC Extraction", test_doc_extraction()))
    test_full_upload_flow()
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅" if passed else "❌"
        print(f"{status} {name}")
    
    # Cleanup
    for test_file in ["test_sample.pdf", "test_sample.docx", "test_sample.doc"]:
        p = Path(test_file)
        if p.exists():
            p.unlink()
    
    all_passed = all(passed for _, passed in results)
    sys.exit(0 if all_passed else 1)
