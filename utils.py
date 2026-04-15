"""
Utility functions for text processing and embeddings.
"""

import os
import re
from typing import List, Tuple
import json


def split_text_into_chunks(text: str, chunk_size: int, overlap: int) -> List[str]:
    """
    Split text into overlapping chunks for RAG processing.
    
    Args:
        text: The text to split
        chunk_size: Size of each chunk in characters
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        
        # Try to break at sentence boundary if not at end
        if end < len(text) and chunk[-1] not in '.!?\n':
            last_period = chunk.rfind('.')
            if last_period > chunk_size * 0.7:  # Only if reasonable split point
                end = start + last_period + 1
                chunk = text[start:end]
        
        chunks.append(chunk.strip())
        start = end - overlap
        
    return [c for c in chunks if c]  # Filter empty chunks


def extract_text_from_file(file_path: str) -> str:
    """
    Extract text from various file formats with robust error handling.
    Tries multiple strategies for each format and falls back gracefully.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Extracted text content or error message
    """
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    # Ensure file exists
    if not os.path.exists(file_path):
        return f"[File not found: {file_path}]"
    
    # Ensure file has content
    try:
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            return "[File is empty - no content to extract]"
    except Exception as e:
        return f"[Cannot read file size: {str(e)}]"
    
    # Text files with encoding fallback
    if ext == '.txt' or ext == '.md':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except (UnicodeDecodeError, UnicodeError):
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                return f"[Error reading {ext} file: {str(e)}]"
        except Exception as e:
            return f"[Error reading {ext} file: {str(e)}]"
    
    elif ext == '.json':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return json.dumps(data, indent=2)
        except json.JSONDecodeError as e:
            return f"[Invalid JSON format: {str(e)}]"
        except Exception as e:
            return f"[Error reading JSON file: {str(e)}]"
    
    elif ext == '.csv':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except (UnicodeDecodeError, UnicodeError):
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                return f"[Error reading CSV file: {str(e)}]"
        except Exception as e:
            return f"[Error reading CSV file: {str(e)}]"
    
    elif ext == '.docx':
        try:
            import docx
            document = docx.Document(file_path)
            text_parts = []
            
            # Extract text from all paragraphs
            for paragraph in document.paragraphs:
                para_text = paragraph.text
                if para_text.strip():
                    text_parts.append(para_text)
            
            # Extract text from tables (if any)
            has_tables = len(document.tables) > 0
            if has_tables:
                text_parts.append("\n--- TABLES ---\n")
                for table_idx, table in enumerate(document.tables, 1):
                    text_parts.append(f"Table {table_idx}:")
                    for row in table.rows:
                        row_cells = [cell.text.strip() for cell in row.cells]
                        row_text = ' | '.join(row_cells)
                        if row_text.strip():
                            text_parts.append(row_text)
                    text_parts.append("")
            
            # Join all text parts
            text = '\n'.join(text_parts)
            print(f"DEBUG .docx: Initial extraction = {len(text)} chars, paragraphs={len(document.paragraphs)}, tables={len(document.tables)}")
            
            # If minimal extraction and we have content, try run-level extraction as fallback
            if (not text.strip() or len(text.strip()) < 20) and len(document.paragraphs) > 0:
                print(f"DEBUG .docx: Initial text minimal, trying run-level extraction")
                try:
                    all_runs = []
                    for paragraph in document.paragraphs:
                        for run in paragraph.runs:
                            if run.text.strip():
                                all_runs.append(run.text)
                    
                    run_text = ' '.join(all_runs)
                    print(f"DEBUG .docx: Run-level extraction = {len(run_text)} chars from {len(all_runs)} runs")
                    
                    if run_text.strip() and len(run_text.strip()) > len(text.strip()):
                        text = run_text
                except Exception as e:
                    print(f"DEBUG .docx: Run-level extraction failed: {e}")
            
            # Normalize whitespace while preserving structure
            lines = text.split('\n')
            cleaned_lines = []
            prev_blank = False
            for line in lines:
                if line.strip():
                    cleaned_lines.append(line.strip())
                    prev_blank = False
                elif not prev_blank:
                    cleaned_lines.append('')  # Keep single blank lines for readability
                    prev_blank = True
            
            text = '\n'.join(cleaned_lines)
            print(f"DEBUG .docx: After cleanup = {len(text)} chars")
            
            # If still nothing, return error
            if not text.strip() or len(text.strip()) < 1:
                return "[DOCX file loaded but no extractable text found. The document may be empty or contain only images/objects.]"
            
            return text
        except ImportError:
            return "[DOCX format detected - python-docx library not installed. Install with: pip install python-docx]"
        except Exception as e:
            print(f"DOCX extraction error details: {str(e)}")
            return f"[DOCX extraction error: {str(e)}]"
    
    elif ext == '.doc':
        """
        Handle both modern .doc files (OOXML-based) and legacy binary .doc files.
        """
        text_extracted = None
        
        # Method 1: Try python-docx (works for newer .doc files)
        try:
            import docx
            document = docx.Document(file_path)
            text = '\n'.join(paragraph.text for paragraph in document.paragraphs)
            if text and text.strip() and len(text.strip()) > 10:
                return text
            text_extracted = text
        except Exception as e:
            pass
        
        # Method 2: Try docx2python
        try:
            from docx2python import docx2python
            doc = docx2python(file_path)
            text_content = doc.text
            if text_content and text_content.strip() and len(text_content.strip()) > 10:
                return text_content
            text_extracted = text_content
        except Exception as e:
            pass
        
        # Method 3: Try using LibreOffice CLI for conversion (if available on Windows)
        try:
            import subprocess
            import tempfile
            # Try to use libreoffice to convert to text
            txt_file = tempfile.NamedTemporaryFile(suffix='.txt', delete=False).name
            result = subprocess.run(
                ['soffice', '--headless', '--convert-to', 'txt', '--outdir', 
                 os.path.dirname(txt_file), file_path],
                capture_output=True,
                timeout=10
            )
            if result.returncode == 0 and os.path.exists(txt_file):
                try:
                    with open(txt_file, 'r', encoding='utf-8', errors='ignore') as f:
                        text = f.read()
                        if text and text.strip() and len(text.strip()) > 10:
                            return text
                        text_extracted = text
                finally:
                    try:
                        os.remove(txt_file)
                    except:
                        pass
        except Exception as e:
            pass
        
        # Method 4: Binary extraction - try to find text in the binary file
        try:
            with open(file_path, 'rb') as f:
                binary_content = f.read()
                # Try to extract ASCII text from binary
                text = ''.join(chr(b) for b in binary_content if 32 <= b < 127 or b in (9, 10, 13))
                # Clean up the extracted text
                text = '\n'.join(line.strip() for line in text.split('\n') if len(line.strip()) > 5)
                if text and len(text.strip()) > 10:
                    return text
                text_extracted = text
        except Exception as e:
            pass
        
        # Method 5: Try reading with various text encodings
        for encoding in ['utf-8', 'utf-16', 'cp1252', 'latin-1', 'ascii']:
            try:
                with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
                    text = f.read()
                    if text and text.strip() and len(text.strip()) > 10:
                        return text
                    text_extracted = text
            except Exception as e:
                pass
        
        # If we got some text from any method, return it even if short
        if text_extracted and text_extracted.strip():
            return text_extracted
        
        return "[DOC file processing failed. The file may be corrupted or in a binary format that cannot be read. Please try converting it to PDF or another supported format.]"
    
    elif ext == '.pdf':
        try:
            from pypdf import PdfReader
            with open(file_path, 'rb') as f:
                reader = PdfReader(f)
                if len(reader.pages) == 0:
                    return "[PDF file loaded but no pages found]"
                
                text_parts = []
                error_pages = []
                
                for page_num, page in enumerate(reader.pages):
                    try:
                        page_text = page.extract_text() or ''
                        if page_text.strip():
                            text_parts.append(page_text)
                        # Note: don't report empty pages as errors, they might be blank
                    except Exception as e:
                        error_pages.append(page_num + 1)
                        print(f"DEBUG PDF: Error extracting page {page_num + 1}: {e}")
                
                # Combine extracted text
                combined_text = '\n'.join(text_parts)
                
                # Return combined text even if some pages failed, as long as we got something
                if combined_text.strip():
                    print(f"DEBUG PDF: Extracted {len(combined_text)} chars from {len(reader.pages)} pages ({len(error_pages)} pages had errors)")
                    return combined_text
                elif error_pages:
                    # All pages had errors
                    return f"[PDF: Could not extract text from any pages (all {len(reader.pages)} pages had errors)]"
                else:
                    # All pages were blank
                    return "[PDF file loaded but all pages are blank]"
        except ImportError:
            return "[PDF format detected - pypdf library not installed. Install with: pip install pypdf]"
        except Exception as e:
            print(f"DEBUG PDF: Top-level error: {e}")
            return f"[PDF extraction error: {str(e)}]"
    
    elif ext in ['.xlsx', '.xls']:
        try:
            from openpyxl import load_workbook
            workbook = load_workbook(file_path)
            text = []
            for sheet in workbook.sheetnames:
                ws = workbook[sheet]
                text.append(f"\n{'='*60}")
                text.append(f"SHEET: {sheet}")
                text.append(f"{'='*60}\n")
                
                # Find rows with actual data
                for row in ws.iter_rows(values_only=True):
                    row_text = ' | '.join(str(cell) if cell is not None else '' for cell in row)
                    if row_text.strip():
                        text.append(row_text)
            
            if not text:
                return "[Excel file loaded but no content found]"
            return '\n'.join(text)
        except ImportError:
            return "[Excel format detected - openpyxl library not installed. Install with: pip install openpyxl]"
        except Exception as e:
            return f"[Excel extraction error: {str(e)}]"
    
    elif ext in ['.pptx', '.ppt']:
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            text = []
            for slide_num, slide in enumerate(prs.slides, 1):
                text.append(f"\n{'='*60}")
                text.append(f"SLIDE {slide_num}")
                text.append(f"{'='*60}\n")
                
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        if shape.text.strip():
                            text.append(shape.text)
            if not text:
                return "[PowerPoint file loaded but no text found]"
            return '\n'.join(text)
        except ImportError:
            return "[PowerPoint format detected - python-pptx library not installed. Install with: pip install python-pptx]"
        except Exception as e:
            return f"[PowerPoint extraction error: {str(e)}]"
    
    elif ext == '.odt':
        try:
            from odf import text, teletype
            from odf.opendocument import load
            doc = load(file_path)
            paragraphs = doc.getElementsByType(text.P)
            text_content = []
            for p in paragraphs:
                p_text = ''.join(teletype.extractText(n) for n in p.childNodes)
                if p_text.strip():
                    text_content.append(p_text)
            if not text_content:
                return "[ODT file loaded but no text found]"
            return '\n'.join(text_content)
        except ImportError:
            return "[ODT format detected - odfpy library not installed. Install with: pip install odfpy]"
        except Exception as e:
            return f"[ODT extraction error: {str(e)}]"
    
    elif ext == '.rtf':
        try:
            # Try using striprtf for RTF files
            try:
                from striprtf.striprtf import rtf_to_text
                with open(file_path, 'r', encoding='utf-8') as f:
                    rtf_content = f.read()
                text_content = rtf_to_text(rtf_content)
                if not text_content.strip():
                    return "[RTF file loaded but no text found]"
                return text_content
            except ImportError:
                # Fallback to basic RTF text extraction
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    rtf_content = f.read()
                # Remove RTF control words
                import re
                text_content = re.sub(r'\\[a-z]+\d*\s*', ' ', rtf_content)
                text_content = re.sub(r'[{}\\]', '', text_content)
                if not text_content.strip():
                    return "[RTF file loaded but no extractable text found]"
                return text_content
        except Exception as e:
            return f"[RTF extraction error: {str(e)}]"
    
    elif ext in ['.html', '.htm']:
        try:
            from html.parser import HTMLParser
            
            class TextExtractor(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text = []
                    self.skip_tags = {'script', 'style', 'head', 'meta'}
                    self.current_tag = None
                
                def handle_starttag(self, tag, attrs):
                    self.current_tag = tag
                
                def handle_endtag(self, tag):
                    self.current_tag = None
                
                def handle_data(self, data):
                    if self.current_tag not in self.skip_tags:
                        text = data.strip()
                        if text:
                            self.text.append(text)
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                html_content = f.read()
            
            parser = TextExtractor()
            parser.feed(html_content)
            text_content = '\n'.join(parser.text)
            
            if not text_content.strip():
                # Try alternative: just remove HTML tags with regex
                import re
                text_content = re.sub(r'<[^>]+>', '\n', html_content)
                text_content = re.sub(r'\s+', ' ', text_content)
            
            if text_content.strip():
                return text_content
            else:
                return "[HTML file loaded but no readable text found]"
        except Exception as e:
            # Fallback: try to extract any text you can
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                # Simple tag removal
                import re
                text = re.sub(r'<[^>]+>', '\n', content)
                if text.strip():
                    return text
            except:
                pass
            return f"[HTML extraction error: {str(e)}]"
    
    elif ext == '.xml':
        try:
            import xml.etree.ElementTree as ET
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            def extract_xml_text(element):
                text = []
                if element.text and element.text.strip():
                    text.append(element.text.strip())
                for child in element:
                    text.extend(extract_xml_text(child))
                if element.tail and element.tail.strip():
                    text.append(element.tail.strip())
                return text
            
            text_content = '\n'.join(extract_xml_text(root))
            if not text_content.strip():
                return "[XML file loaded but no text content found]"
            return text_content
        except Exception as e:
            return f"[XML extraction error: {str(e)}]"
    
    else:
        # Unknown file type - try text reading with multiple encodings
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except (UnicodeDecodeError, UnicodeError):
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception:
                try:
                    with open(file_path, 'r', encoding='cp1252') as f:
                        return f.read()
                except Exception:
                    return (
                        f"[File type '{ext}' - Content could not be extracted. "
                        "The file appears to be binary or uses an unsupported encoding. "
                        "File was uploaded successfully, but text could not be read.]"
                    )
        except Exception as e:
            return (
                f"[File reading error: {str(e)}. "
                "The file was uploaded successfully, but content could not be read.]"
            )


def clean_text(text: str) -> str:
    """
    Clean and normalize text for processing while preserving readability.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text with preserved formatting
    """
    # Remove control characters but keep newlines and tabs
    text = ''.join(ch for ch in text if ch.isprintable() or ch in '\n\t\r')
    
    # Normalize newlines
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Remove excessive blank lines (more than 2 consecutive)
    text = re.sub(r'\n\n\n+', '\n\n', text)
    
    # Remove excessive spaces on each line
    lines = []
    for line in text.split('\n'):
        # Clean up multiple spaces but preserve indentation
        line = re.sub(r'[ \t]+', ' ', line)
        lines.append(line.rstrip())
    
    text = '\n'.join(lines)
    
    # Remove leading/trailing blank lines
    text = text.strip()
    
    return text


def format_for_display(text: str, doc_filename: str = '') -> str:
    """
    Format cleaned text for user-friendly display.
    Adds headers and better spacing for readability.
    
    Args:
        text: Cleaned text to format
        doc_filename: Optional filename to include in header
        
    Returns:
        Formatted text ready for display
    """
    if not text or not text.strip():
        return "[No readable content found in document]"
    
    # Create header
    display_text = ""
    if doc_filename:
        display_text = f"📄 DOCUMENT: {doc_filename}\n{'=' * 60}\n\n"
    
    # Add content with better spacing
    lines = text.split('\n')
    formatted_lines = []
    
    for line in lines:
        line = line.strip()
        if line:
            # Add better spacing around headers (lines that look like headers)
            if line.isupper() and len(line) < 60:
                formatted_lines.append(f"\n▶ {line}")
            else:
                formatted_lines.append(line)
        else:
            # Preserve meaningful blank lines (single blank lines for separation)
            if formatted_lines and formatted_lines[-1] != '':
                formatted_lines.append('')
    
    display_text += '\n'.join(formatted_lines)
    
    # Ensure text ends properly
    if display_text and not display_text.endswith('\n'):
        display_text += '\n'
    
    return display_text


def calculate_token_estimate(text: str) -> int:
    """
    Rough estimate of token count (1 token ≈ 4 characters).
    This is a simple approximation; OpenAI SDK provides exact counts.
    
    Args:
        text: Text to estimate
        
    Returns:
        Approximate token count
    """
    return len(text) // 4


def format_document_context(chunks: List[Tuple[str, float]], max_chars: int = 3000) -> str:
    """
    Format retrieved document chunks into a context string.
    
    Args:
        chunks: List of (text, similarity_score) tuples
        max_chars: Maximum characters to include
        
    Returns:
        Formatted context string
    """
    context = "RETRIEVED DOCUMENTS:\n\n"
    char_count = 0
    
    for i, (chunk, score) in enumerate(chunks, 1):
        chunk_str = f"[Doc {i} - Relevance: {score:.2f}]\n{chunk}\n\n"
        if char_count + len(chunk_str) <= max_chars:
            context += chunk_str
            char_count += len(chunk_str)
        else:
            break
    
    return context if len(context) > 30 else ""


def create_message_summary(messages: List[dict], max_messages: int = 5) -> str:
    """
    Create a summary of recent messages for token efficiency.
    
    Args:
        messages: List of message dictionaries
        max_messages: Maximum recent messages to summarize
        
    Returns:
        Summary of conversation
    """
    recent_messages = messages[-max_messages:]
    summary = "Recent conversation context:\n"
    
    for msg in recent_messages:
        role = msg.get('role', 'unknown')
        content = msg.get('content', '')
        # Truncate long messages
        if len(content) > 200:
            content = content[:200] + "..."
        summary += f"- {role}: {content}\n"
    
    return summary
