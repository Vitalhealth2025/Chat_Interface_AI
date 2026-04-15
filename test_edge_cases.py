#!/usr/bin/env python3
"""Test edge cases that might cause PDF/DOCX upload failures."""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils import extract_text_from_file
from chat_interface import AIChat

def test_edge_cases():
    """Test various edge case files that might fail extraction."""
    print("=" * 60)
    print("Testing Edge Cases for PDF/DOCX")
    print("=" * 60)
    
    try:
        import docx
    except ImportError:
        os.system("pip install python-docx")
    
    test_cases = []
    
    # Test 1: PDF with only spaces/formatting
    print("\n1. PDF with only formatting (no real text)")
    try:
        pdf_minimal = Path("edge_minimal.pdf")
        # Create a minimal PDF with no text
        pdf_content = b"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R>>endobj
4 0 obj<</Length 10>>stream
10 10 m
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
250
%%EOF"""
        with open(pdf_minimal, 'wb') as f:
            f.write(pdf_content)
        
        result = extract_text_from_file(str(pdf_minimal))
        status = "✅" if (not result.startswith('[')) or len(result) > 5 else "⚠"
        print(f"   {status} Result: {result[:60]}")
        test_cases.append(("PDF minimal", result))
        pdf_minimal.unlink()
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # Test 2: DOCX with only images (no text)
    print("\n2. DOCX with no text content")
    try:
        import docx
        doc_notxt = Path("edge_notext.docx")
        doc = docx.Document()
        # Just add empty paragraphs and no text
        for _ in range(3):
            doc.add_paragraph()
        doc.save(str(doc_notxt))
        
        result = extract_text_from_file(str(doc_notxt))
        status = "✅" if (result.startswith('[') or len(result.strip()) == 0) else "⚠"
        print(f"   {status} Result: {result[:80]}")
        test_cases.append(("DOCX no text", result))
        doc_notxt.unlink()
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # Test 3: DOCX with just special characters
    print("\n3. DOCX with special characters only")
    try:
        doc_special = Path("edge_special.docx")
        doc = docx.Document()
        doc.add_paragraph("▶ ► ▷ ◀ ← → ↑ ↓")
        doc.add_paragraph("●■□▲▼◆◊★☆")
        doc.save(str(doc_special))
        
        result = extract_text_from_file(str(doc_special))
        status = "✅" if len(result.strip()) > 0 else "⚠"
        print(f"   {status} Result: {result[:80]}")
        test_cases.append(("DOCX special chars", result))
        doc_special.unlink()
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # Test 4: DOCX with only tables
    print("\n4. DOCX with only table content")
    try:
        doc_table = Path("edge_table.docx")
        doc = docx.Document()
        # Add table but no paragraphs
        table = doc.add_table(rows=2, cols=2)
        table.rows[0].cells[0].text = "Name"
        table.rows[0].cells[1].text = "Value"
        table.rows[1].cells[0].text = "Test"
        table.rows[1].cells[1].text = "Data"
        doc.save(str(doc_table))
        
        result = extract_text_from_file(str(doc_table))
        status = "✅" if len(result.strip()) > 5 else "⚠"
        print(f"   {status} Result: {result[:80]}")
        test_cases.append(("DOCX table only", result))
        doc_table.unlink()
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # Test 5: Mixed content DOCX
    print("\n5. DOCX with mixed content (paragraphs + tables)")
    try:
        doc_mixed = Path("edge_mixed.docx")
        doc = docx.Document()
        doc.add_heading("Title", level=1)
        doc.add_paragraph("Introduction paragraph.")
        
        # Add table
        table = doc.add_table(rows=2, cols=2)
        table.rows[0].cells[0].text = "Header1"
        table.rows[0].cells[1].text = "Header2"
        table.rows[1].cells[0].text = "Row1Col1"
        table.rows[1].cells[1].text = "Row1Col2"
        
        doc.add_paragraph("Conclusion paragraph.")
        doc.save(str(doc_mixed))
        
        result = extract_text_from_file(str(doc_mixed))
        status = "✅" if len(result.strip()) > 20 else "⚠"
        print(f"   {status} Result length: {len(result)} chars")
        test_cases.append(("DOCX mixed", result))
        doc_mixed.unlink()
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("Edge Case Summary")
    print("=" * 60)
    
    for name, result in test_cases:
        is_error = result.startswith('[') and result.endswith(']')
        has_content = len(result.strip()) > 1
        
        status = ""
        if is_error:
            status = "⚠ ERROR"
        elif has_content:
            status = "✅ OK"
        else:
            status = "❌ NO CONTENT"
        
        print(f"{status:12} {name:20} ({len(result):4} chars)")

if __name__ == "__main__":
    test_edge_cases()
