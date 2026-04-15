"""
RAG (Retrieval-Augmented Generation) Pipeline for document processing and retrieval.
"""

from typing import List, Tuple, Dict
import os
import math
from utils import split_text_into_chunks, extract_text_from_file, clean_text, calculate_token_estimate
from config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K_RETRIEVAL, SIMILARITY_THRESHOLD


class SimpleEmbedding:
    """
    Simple embedding using TF-IDF-like scoring without external dependencies.
    For production, use OpenAI embeddings or sentence-transformers.
    """
    
    @staticmethod
    def simple_embed(text: str) -> Dict[str, float]:
        """
        Create a simple embedding using word frequency.
        Returns a dictionary of word -> frequency score.
        """
        words = text.lower().split()
        word_freq = {}
        
        # Common stopwords to ignore
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 
                    'for', 'of', 'with', 'by', 'from', 'is', 'are', 'be', 'was', 'were'}
        
        for word in words:
            cleaned_word = ''.join(c for c in word if c.isalnum())
            if cleaned_word and cleaned_word not in stopwords:
                word_freq[cleaned_word] = word_freq.get(cleaned_word, 0) + 1
        
        # Normalize
        max_freq = max(word_freq.values()) if word_freq else 1
        return {word: freq / max_freq for word, freq in word_freq.items()}
    
    @staticmethod
    def cosine_similarity(vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """
        Calculate cosine similarity between two embedding dictionaries.
        """
        # Get all unique keys
        all_keys = set(vec1.keys()) | set(vec2.keys())
        
        if not all_keys:
            return 0.0
        
        # Calculate dot product
        dot_product = sum(vec1.get(key, 0) * vec2.get(key, 0) for key in all_keys)
        
        # Calculate magnitudes
        mag1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
        mag2 = math.sqrt(sum(v ** 2 for v in vec2.values()))
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        return dot_product / (mag1 * mag2)


class RAGProcessor:
    """
    Retrieval-Augmented Generation processor for managing documents and retrieval.
    """
    
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.documents: List[Dict] = []  # List of {id, filename, chunks, embeddings}
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embedding_model = SimpleEmbedding()
        self.document_counter = 0
        self.last_error: str | None = None
    
    def add_document(self, file_path: str) -> Dict:
        """
        Add and process a document for RAG.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Document metadata dictionary or None if extraction failed
        """
        try:
            self.last_error = None

            # Extract text
            raw_text = extract_text_from_file(file_path)
            
            # Debug: Show extraction result
            print(f"DEBUG: Raw extraction returned {len(raw_text)} characters")
            if len(raw_text) > 0:
                print(f"DEBUG: First 80 chars: {repr(raw_text[:80])}")
            else:
                print(f"DEBUG: Extract returned empty string")
            
            # Check for extraction errors (indicated by error messages in brackets)
            is_error_message = raw_text.startswith('[') and raw_text.endswith(']')
            
            if is_error_message:
                error_msg = raw_text[1:-1]  # Remove brackets
                print(f"DEBUG: Extraction returned error message: {error_msg}")
                
                # These are CRITICAL errors that should fail immediately
                critical_errors = ['not found', 'not installed', 'not exist', 'not supported']
                is_critical = any(err in error_msg.lower() for err in critical_errors)
                
                if is_critical:
                    print(f"[CRITICAL] Extraction error: {error_msg}")
                    self.last_error = error_msg
                    return None
                else:
                    # Non-critical errors (e.g., "blank pages", "no text found", "corrupted")
                    # Try to use error message as content, or accept it as-is
                    print(f"[WARNING] Extraction warning: {error_msg}")
                    # Use the error message as the content - user should know why doc failed
                    text = error_msg
            else:
                # Normal extraction result
                text = clean_text(raw_text)
            
            print(f"DEBUG: After processing: {len(text)} characters")
            if len(text) > 0:
                print(f"DEBUG: Sample: {repr(text[:80])}")
            
            # Final check: do we have any content at all?
            if not text or len(text.strip()) < 1:
                print(f"[ERROR] No extractable content: document appears to be completely empty")
                self.last_error = "No extractable content found in document"
                return None
            
            print(f"[SUCCESS] Extracted {len(text.strip())} characters from {os.path.basename(file_path)}")
            
            print(f"✓ Successfully extracted {len(text.strip())} characters from {os.path.basename(file_path)}")
            
            # Split into chunks
            chunks = split_text_into_chunks(text, self.chunk_size, self.chunk_overlap)
            
            # Create embeddings for chunks
            embeddings = [self.embedding_model.simple_embed(chunk) for chunk in chunks]
            
            # Store document
            doc_id = self.document_counter
            self.document_counter += 1
            
            doc_metadata = {
                'id': doc_id,
                'filename': os.path.basename(file_path),
                'file_path': file_path,
                'chunks': chunks,
                'embeddings': embeddings,
                'token_count': calculate_token_estimate(text),
                'chunk_count': len(chunks),
                'full_text': text,
                'source': os.path.basename(file_path),
                'source_type': 'file'
            }
            
            self.documents.append(doc_metadata)
            
            print(f"✓ Document loaded: {doc_metadata['filename']}")
            print(f"  - Size: {len(text)} characters, ~{doc_metadata['token_count']} tokens")
            print(f"  - Chunks: {len(chunks)}")
            
            return doc_metadata
            
        except Exception as e:
            print(f"✗ Error loading document {file_path}: {str(e)}")
            self.last_error = str(e)
            return None

    def add_text_document(self, text: str, title: str = 'web_content') -> dict:
        """
        Add raw text content as a document source for RAG.
        """
        raw_text = clean_text(text)
        chunks = split_text_into_chunks(raw_text, self.chunk_size, self.chunk_overlap)
        embeddings = [self.embedding_model.simple_embed(chunk) for chunk in chunks]

        doc_id = self.document_counter
        self.document_counter += 1

        doc_metadata = {
            'id': doc_id,
            'filename': title,
            'file_path': None,
            'chunks': chunks,
            'embeddings': embeddings,
            'token_count': calculate_token_estimate(raw_text),
            'chunk_count': len(chunks),
            'full_text': raw_text,
            'source': title,
            'source_type': 'url'
        }

        self.documents.append(doc_metadata)

        print(f"✓ Web content loaded: {title}")
        print(f"  - Size: {len(raw_text)} characters, ~{doc_metadata['token_count']} tokens")
        print(f"  - Chunks: {len(chunks)}")

        return doc_metadata
    
    def retrieve_relevant_chunks(self, query: str, top_k: int = TOP_K_RETRIEVAL, 
                                threshold: float = SIMILARITY_THRESHOLD) -> List[Tuple[str, float, str]]:
        """
        Retrieve the most relevant chunks from documents.
        
        Args:
            query: User query for retrieval
            top_k: Number of chunks to retrieve
            threshold: Minimum similarity score
            
        Returns:
            List of (chunk_text, similarity_score, source_file) tuples
        """
        if not self.documents:
            return []
        
        # Embed query
        query_embedding = self.embedding_model.simple_embed(query)
        
        # Score all chunks
        scored_chunks = []
        for doc in self.documents:
            for chunk_idx, (chunk, embedding) in enumerate(zip(doc['chunks'], doc['embeddings'])):
                similarity = self.embedding_model.cosine_similarity(query_embedding, embedding)
                
                if similarity >= threshold:
                    scored_chunks.append({
                        'text': chunk,
                        'score': similarity,
                        'source': doc['filename'],
                        'doc_id': doc['id'],
                        'chunk_idx': chunk_idx
                    })
        
        # Sort by score and return top-k
        scored_chunks.sort(key=lambda x: x['score'], reverse=True)
        top_chunks = scored_chunks[:top_k]
        
        return [(chunk['text'], chunk['score'], chunk['source']) for chunk in top_chunks]
    
    def clear_documents(self):
        """Clear all loaded documents."""
        self.documents = []
        self.document_counter = 0
        print("✓ Document store cleared")
    
    def list_documents(self) -> List[Dict]:
        """Get list of loaded documents."""
        return [
            {
                'id': doc['id'],
                'filename': doc['filename'],
                'source': doc.get('source'),
                'source_type': doc.get('source_type'),
                'chunks': doc['chunk_count'],
                'tokens': doc['token_count']
            }
            for doc in self.documents
        ]
    
    def get_document_text(self, doc_id: int) -> str:
        """Return the full extracted text for a loaded document, formatted for display."""
        from utils import format_for_display
        for doc in self.documents:
            if doc['id'] == doc_id:
                text = doc.get('full_text', '')
                filename = doc.get('filename', '')
                # Format the text for better readability
                return format_for_display(text, filename)
        return ""
    
    def get_document_context(self, query: str, max_context_tokens: int = 2000) -> str:
        """
        Get formatted context from relevant documents for a query.
        
        Args:
            query: User query
            max_context_tokens: Maximum tokens to include
            
        Returns:
            Formatted context string
        """
        chunks = self.retrieve_relevant_chunks(query)
        
        if not chunks:
            return ""
        
        context = "UPLOADED DOCUMENTS AND FILES (Retrieved Content):\n"
        context += "=" * 60 + "\n\n"
        token_count = 0
        
        for i, (chunk_text, score, source) in enumerate(chunks, 1):
            chunk_tokens = calculate_token_estimate(chunk_text)
            
            if token_count + chunk_tokens <= max_context_tokens:
                context += f"[Document: {source}]\n"
                context += f"{chunk_text}\n\n"
                token_count += chunk_tokens
            else:
                break
        
        context += "=" * 60 + "\n\n"
        return context
