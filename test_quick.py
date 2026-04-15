#!/usr/bin/env python3
"""Quick test of PDF and DOCX extraction without encoding issues."""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils import extract_text_from_file
from chat_interface import AIChat

def quick_test():
    """Quick test of PDF, DOCX, and DOC extraction."""
    print("=" * 60)
    print("Quick PDF/DOCX/DOC Extraction Test")
    print("=" * 60)
    
    try:
        import docx
    except ImportError:
        os.system("pip install python-docx -q")
        import docx
    
    # Create test files
    files = {}
    
    # PDF
    pdf_file = Path("quick_test.pdf")
    pdf_content = b"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R>>endobj
4 0 obj<</Length 56>>stream
BT
/F1 12 Tf
100 750 Td
(PDF test content here) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f
0000000010 00000 n
0000000053 00000 n
0000000102 00000 n
0000000191 00000 n
trailer<</Size 5/Root 1 0 R>>
startxref
304
%%EOF"""
    with open(pdf_file, 'wb') as f:
        f.write(pdf_content)
    files['PDF'] = str(pdf_file)
    
    # DOCX
    docx_file = Path("quick_test.docx")
    doc = docx.Document()
    doc.add_paragraph("DOCX test content here")
    doc.save(str(docx_file))
    files['DOCX'] = str(docx_file)
    
    # DOC
    doc_file = Path("quick_test.doc")
    doc2 = docx.Document()
    doc2.add_paragraph("DOC test content here")
    doc2.save(str(doc_file))
    files['DOC'] = str(doc_file)
    
    # Test each
    print("\nTesting extraction:")
    for name, filepath in files.items():
        print(f"\n{name}:")
        
        # Extract
        text = extract_text_from_file(filepath)
        print(f"  Raw extraction: {len(text)} chars")
        
        # Load via AIChat
        chat = AIChat(enable_rag=True, api_key="test-key")
        result = chat.load_document(filepath)
        
        if result:
            print(f"  Load result: SUCCESS")
            print(f"    - Chunks: {result.get('chunks')}")
            print(f"    - Tokens: {result.get('token_count')}")
        else:
            print(f"  Load result: FAILED")
    
    # Cleanup
    for filepath in files.values():
        try:
            Path(filepath).unlink()
        except:
            pass
    
    print("\n" + "=" * 60)
    print("Test Complete - All formats should load successfully")
    print("=" * 60)

if __name__ == "__main__":
    quick_test()
