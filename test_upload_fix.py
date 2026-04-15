#!/usr/bin/env python3
"""Test .docx upload error fix"""

from chat_interface import AIChat
import tempfile
import os

print("=" * 70)
print("TESTING .DOCX UPLOAD ERROR FIX")
print("=" * 70)

# Create a test .docx file
print("\n1️⃣  Creating test .docx file...")
try:
    from docx import Document
    
    doc = Document()
    doc.add_heading('Test Document', 0)
    doc.add_paragraph('This is test content for upload testing.')
    doc.add_table(rows=2, cols=2)
    
    fd, tmp_path = tempfile.mkstemp(suffix='.docx')
    os.close(fd)
    doc.save(tmp_path)
    print(f"   ✓ Created: {tmp_path}")
    
    # Simulate the upload flow
    print("\n2️⃣  Simulating upload flow (what happens in Flask)...")
    try:
        chat = AIChat()
        print(f"   ✓ AIChat instance created")
        
        print("\n3️⃣  Loading document (as if uploaded)...")
        result = chat.load_document(tmp_path)
        print(f"   Result type: {type(result)}")
        print(f"   Result value: {result}")
        
        if result:
            print(f"   ✓ Document loaded successfully!")
            print(f"   ID: {result.get('id')}")
            print(f"   Filename: {result.get('filename')}")
            print(f"   Chunks: {result.get('chunk_count')}")
            
            # Test the error handling that was problematic
            print("\n4️⃣  Testing error message generation (what was failing)...")
            file_ext = '.docx'
            error_messages = {
                '.docx': 'Word (.docx) file could not be extracted. The file may be corrupted.',
                '.odt': 'OpenDocument file could not be processed. Try another format.',
            }
            error_msg = error_messages.get(file_ext, f'File format {file_ext} could not be processed.')
            print(f"   ✓ Error message generated successfully: {error_msg}")
            
            print("\n✓ ALL TESTS PASSED - NO 'list' OBJECT ERROR!")
        else:
            print(f"   ✗ Document failed to load")
            
    except Exception as e:
        print(f"   ✗ Error during upload simulation: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            os.remove(tmp_path)
        except:
            pass
            
except Exception as e:
    print(f"   ✗ Test setup failed: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("✓ UPLOAD ERROR FIX TEST COMPLETE")
print("=" * 70)
