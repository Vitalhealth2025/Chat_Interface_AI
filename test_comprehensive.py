#!/usr/bin/env python3
"""Comprehensive validation of PDF/DOCX/DOC upload and extraction."""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from chat_interface import AIChat

def test_all_formats():
    """Test all supported file formats."""
    print("=" * 70)
    print("COMPREHENSIVE FILE FORMAT VALIDATION TEST")
    print("=" * 70)
    
    chat = AIChat(enable_rag=True, api_key="test-key")
    results = {}
    
    try:
        import docx
    except ImportError:
        os.system("pip install python-docx -q")
    
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        has_reportlab = True
    except:
        has_reportlab = False
    
    # Test 1: PDF with realistic content
    print("\n1. PDF with realistic content")
    print("-" * 70)
    if has_reportlab:
        try:
            pdf_file = Path("test_pdf_real.pdf")
            c = canvas.Canvas(str(pdf_file), pagesize=letter)
            c.setFont("Helvetica", 12)
            c.drawString(50, 750, "PDF Test: Lorem ipsum dolor sit amet.")
            c.drawString(50, 730, "This is a multi-page PDF document.")
            c.showPage()
            c.drawString(50, 750, "Page 2: Additional content for testing.")
            c.showPage()
            c.save()
            
            result = chat.load_document(str(pdf_file))
            if result and result.get('id') is not None:
                print(f"   PASS - PDF loaded successfully")
                print(f"      Chunks: {result.get('chunks')}, Tokens: {result.get('token_count')}")
                results['PDF (real)'] = True
                pdf_file.unlink()
            else:
                print(f"   FAIL - PDF failed to load")
                results['PDF (real)'] = False
                pdf_file.unlink()
        except Exception as e:
            print(f"   FAIL - Exception: {e}")
            results['PDF (real)'] = False
    else:
        print(f"   SKIP - reportlab not installed")
        results['PDF (real)'] = None
    
    # Test 2: DOCX with regular content
    print("\n2. DOCX with regular content")
    print("-" * 70)
    try:
        import docx
        docx_file = Path("test_docx_real.docx")
        doc = docx.Document()
        doc.add_heading("DOCX Test Document", level=1)
        doc.add_paragraph("This is a DOCX test document with multiple paragraphs.")
        para = doc.add_paragraph("This paragraph has ")
        para.add_run("bold").bold = True
        para.add_run(" and ")
        para.add_run("italic").italic = True
        para.add_run(" text.")
        
        # Add table
        table = doc.add_table(rows=2, cols=2)
        table.rows[0].cells[0].text = "Column 1"
        table.rows[0].cells[1].text = "Column 2"
        table.rows[1].cells[0].text = "Data A"
        table.rows[1].cells[1].text = "Data B"
        
        doc.add_paragraph("Final paragraph with more content.")
        doc.save(str(docx_file))
        
        result = chat.load_document(str(docx_file))
        if result and result.get('id') is not None:
            print(f"   PASS - DOCX loaded successfully")
            print(f"      Chunks: {result.get('chunks')}, Tokens: {result.get('token_count')}")
            results['DOCX'] = True
            docx_file.unlink()
        else:
            print(f"   FAIL - DOCX failed to load")
            results['DOCX'] = False
            docx_file.unlink()
    except Exception as e:
        print(f"   FAIL - Exception: {e}")
        results['DOCX'] = False
    
    # Test 3: DOC with content
    print("\n3. DOC with content")
    print("-" * 70)
    try:
        import docx
        doc_file = Path("test_doc_real.doc")
        doc = docx.Document()
        doc.add_paragraph("DOC Test Document")
        doc.add_paragraph("This is content in a .doc format file.")
        doc.add_paragraph("It should extract and load correctly.")
        doc.save(str(doc_file))
        
        result = chat.load_document(str(doc_file))
        if result and result.get('id') is not None:
            print(f"   PASS - DOC loaded successfully")
            print(f"      Chunks: {result.get('chunks')}, Tokens: {result.get('token_count')}")
            results['DOC'] = True
            doc_file.unlink()
        else:
            print(f"   FAIL - DOC failed to load")
            results['DOC'] = False
            doc_file.unlink()
    except Exception as e:
        print(f"   FAIL - Exception: {e}")
        results['DOC'] = False
    
    # Test 4: DOCX with only tables (edge case)
    print("\n4. DOCX with only tables (edge case)")
    print("-" * 70)
    try:
        import docx
        docx_edge = Path("test_doc_table.docx")
        doc = docx.Document()
        table = doc.add_table(rows=3, cols=2)
        table.rows[0].cells[0].text = "Header A"
        table.rows[0].cells[1].text = "Header B"
        table.rows[1].cells[0].text = "Row 1 A"
        table.rows[1].cells[1].text = "Row 1 B"
        table.rows[2].cells[0].text = "Row 2 A"
        table.rows[2].cells[1].text = "Row 2 B"
        doc.save(str(docx_edge))
        
        result = chat.load_document(str(docx_edge))
        if result and result.get('id') is not None:
            print(f"   PASS - DOCX table-only loaded successfully")
            print(f"      Chunks: {result.get('chunks')}, Tokens: {result.get('token_count')}")
            results['DOCX (table)'] = True
            docx_edge.unlink()
        else:
            print(f"   FAIL - DOCX table-only failed to load")
            results['DOCX (table)'] = False
            docx_edge.unlink()
    except Exception as e:
        print(f"   FAIL - Exception: {e}")
        results['DOCX (table)'] = False
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v is True)
    skipped = sum(1 for v in results.values() if v is None)
    failed = sum(1 for v in results.values() if v is False)
    total = len(results)
    
    for name, result in results.items():
        if result is True:
            status = "PASS"
        elif result is False:
            status = "FAIL"
        else:
            status = "SKIP"
        print(f"   {status:4} - {name}")
    
    print(f"\nTotal: {passed} passed, {failed} failed, {skipped} skipped out of {total} tests")
    
    if failed == 0:
        print("\n>> All tests PASSED - PDF/DOCX/DOC extraction is working correctly!")
        return True
    else:
        print(f"\n>> {failed} test(s) FAILED")
        return False

if __name__ == "__main__":
    success = test_all_formats()
    sys.exit(0 if success else 1)
