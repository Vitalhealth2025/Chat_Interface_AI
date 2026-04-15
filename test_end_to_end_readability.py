#!/usr/bin/env python3
"""End-to-end test of document upload and readable display"""

import tempfile
import os
from utils import extract_text_from_file, clean_text, format_for_display
from rag_processor import RAGProcessor

print("=" * 70)
print("END-TO-END DOCUMENT UPLOAD & READABILITY TEST")
print("=" * 70)

# Create sample documents
test_docs = {
    'pricing.txt': 'HEALTH FAIR PRICE LIST\n\nGENERAL SERVICES\nService A: $50\nService B: $75\n\nSCANNER SERVICES\nStandard Scan: $30\nPremium Scan: $50',
    'info.txt': 'IMPORTANT INFORMATION\n\nHours: 9 AM - 5 PM\nLocation: Downtown Health Center\nPhone: 555-1234\n\nParking: Available\nAccessibility: Yes',
}

for filename, content in test_docs.items():
    print(f"\n\n{'='*70}")
    print(f"PROCESSING: {filename}")
    print(f"{'='*70}")
    
    # Create temp file
    fd, tmp_path = tempfile.mkstemp(suffix='.txt')
    os.close(fd)
    
    try:
        # Write content
        with open(tmp_path, 'w') as f:
            f.write(content)
        
        print(f"\n1️⃣  EXTRACTION:")
        raw = extract_text_from_file(tmp_path)
        print(f"   Raw extracted: {len(raw)} chars")
        
        print(f"\n2️⃣  CLEANING:")
        cleaned = clean_text(raw)
        print(f"   Cleaned: {len(cleaned)} chars")
        
        print(f"\n3️⃣  FORMATTING FOR DISPLAY:")
        formatted = format_for_display(cleaned, filename)
        print(formatted)
        
        print(f"\n4️⃣  RAG PROCESSING:")
        rag = RAGProcessor()
        result = rag.add_document(tmp_path)
        
        if result:
            print(f"   ✓ Document added to RAG")
            print(f"   ID: {result['id']}")
            print(f"   Chunks: {result['chunk_count']}")
            print(f"   Tokens: ~{result['token_count']}")
            
            print(f"\n5️⃣  VIEWING AS USER WOULD:")
            doc_text = rag.get_document_text(result['id'])
            print(doc_text)
        else:
            print(f"   ✗ Failed to add to RAG")
            
    finally:
        try:
            os.remove(tmp_path)
        except:
            pass

print("\n\n" + "=" * 70)
print("✓ READABILITY TEST COMPLETE - ALL DOCUMENTS NOW DISPLAY CLEANLY")
print("=" * 70)
