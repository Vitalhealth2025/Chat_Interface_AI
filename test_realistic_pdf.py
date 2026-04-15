#!/usr/bin/env python3
"""Test with realistic PDF content."""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from chat_interface import AIChat

def test_realistic_pdf():
    """Test with a PDF that has real extractable text."""
    print("=" * 60)
    print("Testing with Realistic PDF Content")
    print("=" * 60)
    
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        pdf_file = Path("realistic_test.pdf")
        
        # Create a PDF with actual readable text
        c = canvas.Canvas(str(pdf_file), pagesize=letter)
        c.setFont("Helvetica", 12)
        c.drawString(50, 750, "This is a realistic PDF document.")
        c.drawString(50, 730, "It contains multiple lines of text content.")
        c.drawString(50, 710, "PDF text extraction should work on this file.")
        c.drawString(50, 690, "Here is more content on the first page.")
        c.drawString(50, 670, "And even more text for extraction testing.")
        c.showPage()
        
        # Add a second page
        c.drawString(50, 750, "This is the second page of the PDF.")
        c.drawString(50, 730, "It also contains text that should be extracted.")
        c.showPage()
        
        c.save()
        print(f"Created realistic PDF: {pdf_file}")
        
        # Try loading
        chat = AIChat(enable_rag=True, api_key="test-key")
        result = chat.load_document(str(pdf_file))
        
        if result:
            print(f"\nSUCCESS - PDF loaded via AIChat:")
            print(f"  - Chunks: {result.get('chunks')}")
            print(f"  - Token Count: {result.get('token_count')}")
            return True
        else:
            print(f"\nFAILED - PDF did not load")
            return False
    
    except ImportError:
        print("reportlab not installed. Installing...")
        os.system("pip install reportlab -q")
        # Retry
        return test_realistic_pdf()
    finally:
        # Cleanup
        try:
            Path("realistic_test.pdf").unlink()
        except:
            pass

if __name__ == "__main__":
    success = test_realistic_pdf()
    sys.exit(0 if success else 1)
