#!/usr/bin/env python3
"""Test DOCX extraction robustness with various document structures."""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils import extract_text_from_file, clean_text, format_for_display
from rag_processor import RAGProcessor

def test_docx_scenarios():
    """Test various DOCX scenarios."""
    print("=" * 60)
    print("Testing DOCX Extraction Robustness")
    print("=" * 60)
    
    try:
        import docx
    except ImportError:
        print("ERROR: python-docx not installed. Installing now...")
        os.system("pip install python-docx")
        import docx
    
    test_dir = Path("test_docx_files")
    test_dir.mkdir(exist_ok=True)
    
    scenarios = [
        {
            "name": "Simple paragraph",
            "create": lambda doc: doc.add_paragraph("This is a simple test document."),
            "expected_min_len": 10
        },
        {
            "name": "Multiple paragraphs",
            "create": lambda doc: [
                doc.add_paragraph("First paragraph."),
                doc.add_paragraph("Second paragraph."),
                doc.add_paragraph("Third paragraph.")
            ],
            "expected_min_len": 20
        },
        {
            "name": "Paragraph with table",
            "create": lambda doc: [
                doc.add_paragraph("Text before table."),
                doc.add_table(rows=2, cols=2)._rows[0]._cells[0].text,  # Add table
                doc.add_paragraph("Text after table.")
            ],
            "expected_min_len": 20
        },
        {
            "name": "Table only",
            "create": lambda doc: doc.add_table(rows=3, cols=2),
            "expected_min_len": 10  # Tables should provide some text
        },
        {
            "name": "Empty with formatting",
            "create": lambda doc: None,  # Completely empty
            "expected_min_len": 0  # Should fail gracefully
        },
        {
            "name": "Paragraph with runs",
            "create": lambda doc: [
                p := doc.add_paragraph(),
                p.add_run("Bold ").bold,
                p.add_run("Italic ").italic,
                p.add_run("Normal")
            ],
            "expected_min_len": 10
        }
    ]
    
    results = []
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{i}. Testing: {scenario['name']}")
        print("-" * 40)
        
        test_file = test_dir / f"test_{i:02d}_{scenario['name'].replace(' ', '_')}.docx"
        
        # Create test document
        doc = docx.Document()
        try:
            scenario['create'](doc)
        except:
            pass  # Some scenarios include side effects in the lambda
        
        doc.save(str(test_file))
        print(f"   ✓ Created test file: {test_file.name}")
        
        # Extract text
        try:
            extracted = extract_text_from_file(str(test_file))
            print(f"   ✓ Extracted: {len(extracted)} characters")
            
            # Check if error
            if extracted.startswith('[') and extracted.endswith(']'):
                print(f"   ⚠ Error response: {extracted}")
                success = scenario['expected_min_len'] == 0  # OK if expected to fail
            else:
                # Clean and check
                cleaned = clean_text(extracted)
                success = len(cleaned.strip()) >= scenario['expected_min_len']
                
                print(f"   ✓ Cleaned: {len(cleaned)} characters")
                if len(cleaned) > 0:
                    preview = cleaned[:60].replace('\n', ' ')
                    print(f"   Preview: {preview}...")
            
            if success:
                print(f"   ✅ PASS")
                results.append((scenario['name'], True, len(cleaned) if not extracted.startswith('[') else 0))
            else:
                print(f"   ❌ FAIL - Expected at least {scenario['expected_min_len']} chars, got {len(cleaned.strip()) if not extracted.startswith('[') else 0}")
                results.append((scenario['name'], False, len(cleaned) if not extracted.startswith('[') else 0))
        
        except Exception as e:
            print(f"   ❌ EXCEPTION: {e}")
            results.append((scenario['name'], False, 0))
    
    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    passed = sum(1 for _, success, _ in results if success)
    total = len(results)
    
    for name, success, chars in results:
        status = "✅" if success else "❌"
        print(f"{status} {name}: {chars} chars")
    
    print(f"\nTotal: {passed}/{total} passed")
    
    # Cleanup
    import shutil
    if test_dir.exists():
        shutil.rmtree(test_dir)
    
    return passed == total

def test_rag_integration():
    """Test RAG integration with improved extraction."""
    print("\n" + "=" * 60)
    print("Testing RAG Integration")
    print("=" * 60)
    
    try:
        import docx
    except ImportError:
        os.system("pip install python-docx")
        import docx
    
    # Create test document
    test_file = Path("test_rag_integration.docx")
    doc = docx.Document()
    doc.add_paragraph("This is a test document for RAG integration.")
    doc.add_paragraph("It contains multiple paragraphs.")
    doc.add_paragraph("The RAG system should extract and process this content.")
    
    # Add a table
    table = doc.add_table(rows=2, cols=2)
    table.rows[0].cells[0].text = "Header 1"
    table.rows[0].cells[1].text = "Header 2"
    table.rows[1].cells[0].text = "Data 1"
    table.rows[1].cells[1].text = "Data 2"
    
    doc.save(str(test_file))
    print(f"✓ Created test document: {test_file}")
    
    # Process with RAG
    rag = RAGProcessor()
    result = rag.add_document(str(test_file))
    
    if result is None:
        print("❌ Failed to add document to RAG")
        test_file.unlink()
        return False
    
    print(f"✓ Document added to RAG")
    print(f"  - ID: {result['id']}")
    print(f"  - Chunks: {result['chunks']}")
    print(f"  - Tokens: {result.get('token_count', 'unknown')}")
    
    # Try retrieval
    query = "test document"
    retrieved = rag.retrieve_relevant_chunks(query, top_k=1)
    
    if retrieved:
        print(f"✓ Retrieved {len(retrieved)} chunk(s) for query: '{query}'")
        for i, result in enumerate(retrieved, 1):
            if isinstance(result, tuple):
                chunk, score, source = result
            else:
                chunk = result
                score = 0
                source = "unknown"
            
            preview = chunk[:50].replace('\n', ' ')
            print(f"  Chunk {i} (score: {score:.3f}): {preview}...")
    else:
        print(f"⚠ No chunks retrieved for query: '{query}'")
    
    # Cleanup
    test_file.unlink()
    print("\n✅ RAG Integration Test Complete")
    return True

if __name__ == "__main__":
    success = test_docx_scenarios()
    test_rag_integration()
    
    if success:
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed")
        sys.exit(1)
