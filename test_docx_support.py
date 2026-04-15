#!/usr/bin/env python3
"""Test .docx file extraction support"""

from utils import extract_text_from_file, clean_text, format_for_display
import tempfile
import os

print("=" * 70)
print("TESTING .DOCX FILE SUPPORT")
print("=" * 70)

# Test 1: Create a simple .docx file using python-docx
print("\n1️⃣  Creating test .docx file...")
try:
    from docx import Document
    from docx.shared import Pt
    
    # Create document
    doc = Document()
    
    # Add paragraphs
    doc.add_heading('Health Fair Price List', 0)
    doc.add_paragraph('Updated: April 2026')
    
    doc.add_heading('General Services', level=1)
    doc.add_paragraph('Service A: $50')
    doc.add_paragraph('Service B: $75')
    doc.add_paragraph('Service C: $100')
    
    doc.add_heading('Scanner Services', level=1)
    doc.add_paragraph('Standard Scanner: $30')
    doc.add_paragraph('Premium Scanner: $50')
    doc.add_paragraph('Emergency Scanner: $75')
    
    # Add a table
    table = doc.add_table(rows=4, cols=3)
    table.style = 'Light Grid Accent 1'
    
    # Header row
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Service Type'
    hdr_cells[1].text = 'Standard'
    hdr_cells[2].text = 'Rush'
    
    # Data rows
    row_data = [
        ['Scan', '$30', '$50'],
        ['Analysis', '$40', '$60'],
        ['Report', '$20', '$30'],
    ]
    
    for i, row_data_item in enumerate(row_data, 1):
        cells = table.rows[i].cells
        for j, val in enumerate(row_data_item):
            cells[j].text = val
    
    # Save temp file
    fd, tmp_path = tempfile.mkstemp(suffix='.docx')
    os.close(fd)
    doc.save(tmp_path)
    print(f"   ✓ Created test .docx file: {tmp_path}")
    
    # Test 2: Extract text
    print("\n2️⃣  Extracting text from .docx...")
    raw_text = extract_text_from_file(tmp_path)
    
    if raw_text.startswith('['):
        print(f"   ✗ Error: {raw_text}")
    else:
        print(f"   ✓ Successfully extracted {len(raw_text)} characters")
        
        # Test 3: Clean
        print("\n3️⃣  Cleaning extracted text...")
        cleaned = clean_text(raw_text)
        print(f"   ✓ Cleaned to {len(cleaned)} characters")
        
        # Test 4: Format for display
        print("\n4️⃣  Formatting for display...")
        formatted = format_for_display(cleaned, "Health_Fair_Price_List.docx")
        print(formatted)
        
        print("\n5️⃣  RAG Processing...")
        from rag_processor import RAGProcessor
        rag = RAGProcessor()
        result = rag.add_document(tmp_path)
        
        if result:
            print(f"   ✓ Document added to RAG successfully!")
            print(f"   ID: {result['id']}")
            print(f"   Chunks: {result['chunk_count']}")
            print(f"   ~{result['token_count']} tokens")
        else:
            print(f"   ✗ Failed to add document to RAG")
    
    # Clean up
    os.remove(tmp_path)
    print(f"\n✓ Test file cleaned up")
    
except Exception as e:
    print(f"   ✗ Exception: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("✓ .DOCX SUPPORT TEST COMPLETE")
print("=" * 70)
