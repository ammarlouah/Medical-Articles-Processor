"""
PDF processor for medical research articles
"""

import re
import PyPDF2
import pdfplumber
from typing import Dict, List, Optional, Tuple
import spacy

class PDFProcessor:
    """Advanced PDF processor for medical research articles"""
    
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        
    def extract_text_with_bbox(self, pdf_path: str) -> List[Dict]:
        """
        Extract text with bounding boxes and structural information
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of pages with text and metadata
        """
        pages = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # Extract text with positions
                    text = page.extract_text()
                    words = page.extract_words(
                        keep_blank_chars=False,
                        use_text_flow=True,
                        extra_attrs=["fontname", "size"]
                    )
                    
                    # Extract tables if any
                    tables = page.extract_tables()
                    
                    pages.append({
                        'page_number': page_num + 1,
                        'text': text,
                        'words': words,
                        'tables': tables,
                        'height': page.height,
                        'width': page.width
                    })
                    
        except Exception as e:
            print(f"pdfplumber failed: {e}")
            # Fallback to simple extraction
            pages = self._fallback_extraction(pdf_path)
            
        return pages
    
    def _fallback_extraction(self, pdf_path: str) -> List[Dict]:
        """Fallback extraction using PyPDF2"""
        pages = []
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text:
                        pages.append({
                            'page_number': page_num + 1,
                            'text': text,
                            'words': [],
                            'tables': [],
                            'height': 0,
                            'width': 0
                        })
                        
        except Exception as e:
            print(f"Fallback extraction failed: {e}")
            
        return pages
    
    def extract_sections_intelligent(self, pages: List[Dict]) -> Dict[str, str]:
        """
        Intelligently extract sections using multiple strategies
        
        Args:
            pages: List of page dictionaries
            
        Returns:
            Dictionary with extracted sections
        """
        sections = {}
        
        # Strategy 1: Pattern-based extraction
        all_text = "\n".join([p['text'] for p in pages])
        sections.update(self._pattern_extract(all_text))
        
        # Strategy 2: Structural extraction (for two-column layouts)
        if not sections.get('abstract') or not sections.get('conclusion'):
            sections.update(self._structural_extract(pages))
        
        # Strategy 3: Heuristic extraction
        if not sections.get('abstract'):
            sections['abstract'] = self._heuristic_abstract(pages)
        
        if not sections.get('conclusion'):
            sections['conclusion'] = self._heuristic_conclusion(pages)
        
        return sections
    
    def _pattern_extract(self, text: str) -> Dict[str, str]:
        """Extract sections using regular expressions"""
        sections = {}
        
        # Abstract patterns - more comprehensive
        abstract_patterns = [
            # Pattern 1: "Abstract" followed by text until next section
            r'(?i)Abstract\s*(?:Background)?\s*[:\-]?\s*(.*?)(?=\s*(?:Background|Introduction|Keywords|Key\s+words|1\.|2\.|\n\s*\n\s*[A-Z]))',
            # Pattern 2: Between Abstract and Introduction
            r'(?i)Abstract\s*(.*?)(?=\s*Introduction\b)',
            # Pattern 3: First paragraph after Abstract header
            r'(?i)^Abstract\s*\n+(.*?)(?=\n\s*\n)',
        ]
        
        for pattern in abstract_patterns:
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                abstract_text = match.group(1).strip()
                if len(abstract_text) > 100:  # Valid abstract should be substantial
                    sections['abstract'] = self._clean_section_text(abstract_text)
                    break
        
        # Conclusion patterns
        conclusion_patterns = [
            # Pattern 1: "Conclusion" followed by text until References
            r'(?i)Conclusion(s?)\s*(?:and\s+discussion)?\s*[:\-]?\s*(.*?)(?=\s*(?:References|Acknowledgments|Acknowledgements|Funding|Declaration|Competing\s+interests))',
            # Pattern 2: "Conclusion" at the end of document
            r'(?i)Conclusion(s?)\s*(?:and\s+discussion)?\s*[:\-]?\s*(.*?)$',
            # Pattern 3: Last major section before references
            r'(?i)(?:Discussion\s+and\s+)?Conclusion(s?)\s*(.*?)(?=\s*\n\s*\n\s*References?\b)',
        ]
        
        for pattern in conclusion_patterns:
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                conclusion_text = match.group(2).strip() if match.lastindex == 2 else match.group(1).strip()
                if len(conclusion_text) > 50:
                    sections['conclusion'] = self._clean_section_text(conclusion_text)
                    break
        
        return sections
    
    def _structural_extract(self, pages: List[Dict]) -> Dict[str, str]:
        """
        Extract sections based on PDF structure and formatting
        
        Args:
            pages: Pages with word-level information
            
        Returns:
            Dictionary with sections
        """
        sections = {}
        
        # Look for abstract in first 2 pages
        abstract_text = []
        for page in pages[:2]:
            if page['words']:
                # Look for "ABSTRACT" in larger font or at the top
                abstract_found = False
                for i, word in enumerate(page['words']):
                    if word['text'].lower() == 'abstract':
                        abstract_found = True
                        # Collect text after "ABSTRACT"
                        for j in range(i + 1, min(i + 50, len(page['words']))):
                            next_word = page['words'][j]
                            # Stop if we hit another section header
                            if next_word['text'].lower() in ['background', 'introduction', 'keywords']:
                                break
                            abstract_text.append(next_word['text'])
                        break
                
                if abstract_found:
                    break
        
        if abstract_text:
            sections['abstract'] = ' '.join(abstract_text)
        
        # Look for conclusion in last 3 pages
        conclusion_text = []
        for page in pages[-3:]:
            if page['words']:
                # Look for "CONCLUSION" in the text
                page_text_lower = page['text'].lower()
                if 'conclusion' in page_text_lower:
                    # Find position
                    conclusion_start = page_text_lower.find('conclusion')
                    # Extract from that position
                    conclusion_content = page['text'][conclusion_start:]
                    # Clean up
                    conclusion_content = re.sub(r'^.*?conclusion\s*', '', conclusion_content, flags=re.IGNORECASE)
                    conclusion_content = re.split(r'\n\s*(?:References|Acknowledgments|Funding)\b', conclusion_content)[0]
                    
                    if conclusion_content and len(conclusion_content.strip()) > 50:
                        conclusion_text.append(conclusion_content.strip())
        
        if conclusion_text:
            sections['conclusion'] = ' '.join(conclusion_text)
        
        return sections
    
    def _heuristic_abstract(self, pages: List[Dict]) -> str:
        """
        Heuristic method to find abstract when patterns fail
        
        Args:
            pages: List of page dictionaries
            
        Returns:
            Abstract text
        """
        abstract = ""
        
        if not pages:
            return abstract
        
        # Strategy 1: Look at first page, take first substantial paragraph
        first_page_text = pages[0]['text']
        paragraphs = re.split(r'\n\s*\n', first_page_text)
        
        # Filter and score paragraphs
        scored_paragraphs = []
        for i, para in enumerate(paragraphs[:10]):  # Only check first 10 paragraphs
            if para.strip():
                score = 0
                para_lower = para.lower()
                
                # Scoring criteria
                if i == 0:
                    score += 3  # First paragraph often important
                
                if 'purpose' in para_lower or 'objective' in para_lower:
                    score += 5
                
                if 'method' in para_lower:
                    score += 3
                
                if 'result' in para_lower or 'findings' in para_lower:
                    score += 3
                
                if 'conclusion' in para_lower:
                    score += 2
                
                # Length scoring (abstracts are usually 150-300 words)
                word_count = len(para.split())
                if 100 <= word_count <= 400:
                    score += 2
                
                scored_paragraphs.append((score, para))
        
        if scored_paragraphs:
            # Sort by score and take top
            scored_paragraphs.sort(key=lambda x: x[0], reverse=True)
            top_para = scored_paragraphs[0][1]
            
            # If it looks like an abstract, use it
            if self._looks_like_abstract(top_para):
                abstract = top_para
        
        return abstract
    
    def _heuristic_conclusion(self, pages: List[Dict]) -> str:
        """
        Heuristic method to find conclusion
        
        Args:
            pages: List of page dictionaries
            
        Returns:
            Conclusion text
        """
        conclusion = ""
        
        if not pages:
            return conclusion
        
        # Strategy 1: Look at last pages for concluding paragraphs
        last_pages_text = "\n".join([p['text'] for p in pages[-3:]])
        
        # Split into paragraphs
        paragraphs = re.split(r'\n\s*\n', last_pages_text)
        
        # Look for concluding paragraphs
        concluding_paragraphs = []
        for para in paragraphs[-10:]:  # Last 10 paragraphs
            if para.strip():
                para_lower = para.lower()
                
                # Check for conclusion indicators
                conclusion_indicators = [
                    'in conclusion', 'to conclude', 'in summary',
                    'our study shows', 'we found that', 'the results demonstrate',
                    'therefore', 'thus', 'hence', 'overall', 'taken together'
                ]
                
                for indicator in conclusion_indicators:
                    if indicator in para_lower:
                        concluding_paragraphs.append(para)
                        break
        
        if concluding_paragraphs:
            # Take the longest concluding paragraph (usually the main conclusion)
            concluding_paragraphs.sort(key=len, reverse=True)
            conclusion = concluding_paragraphs[0]
        
        return conclusion
    
    def _looks_like_abstract(self, text: str) -> bool:
        """
        Determine if text looks like an abstract
        
        Args:
            text: Text to evaluate
            
        Returns:
            True if text appears to be an abstract
        """
        if not text or len(text) < 50:
            return False
        
        text_lower = text.lower()
        
        # Check for common abstract elements
        indicators = [
            'background', 'purpose', 'objective', 'aim',
            'method', 'patients', 'materials',
            'result', 'findings', 'conclusion',
            'study', 'research', 'investigate'
        ]
        
        indicator_count = sum(1 for indicator in indicators if indicator in text_lower)
        
        # Check structure
        sentences = re.split(r'[.!?]', text)
        
        # Abstracts usually have 4-8 sentences
        if 3 <= len(sentences) <= 10:
            return indicator_count >= 2
        
        return False
    
    def _clean_section_text(self, text: str) -> str:
        """
        Clean extracted section text
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove citations like [1], [2-4], (Smith et al., 2020)
        text = re.sub(r'\[[^\]]*\]', '', text)  # Remove brackets citations
        text = re.sub(r'\([^)]*\)', '', text)  # Remove parentheses citations
        
        # Remove URLs
        text = re.sub(r'https?://\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove figure/table references
        text = re.sub(r'(?:Fig|Figure|Table)\s+\d+[.:]?', '', text, flags=re.IGNORECASE)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n+', ' ', text)
        
        # Remove extra punctuation
        text = re.sub(r'\.{2,}', '.', text)
        
        return text.strip()
    
    def extract_abstract_and_conclusion(self, pdf_path: str) -> Tuple[str, str]:
        """
        Main method to extract abstract and conclusion
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (abstract, conclusion)
        """
        print(f"Extracting sections from: {pdf_path}")
        
        # Extract structured content
        pages = self.extract_text_with_bbox(pdf_path)
        
        if not pages:
            raise ValueError(f"Could not extract any content from {pdf_path}")
        
        # Extract sections using multiple strategies
        sections = self.extract_sections_intelligent(pages)
        
        abstract = sections.get('abstract', '')
        conclusion = sections.get('conclusion', '')
        
        # Post-processing
        if abstract:
            abstract = self._post_process_abstract(abstract)
        
        if conclusion:
            conclusion = self._post_process_conclusion(conclusion)
        
        return abstract, conclusion
    
    def _post_process_abstract(self, abstract: str) -> str:
        """Post-process abstract text"""
        # Remove "Abstract" header if present
        abstract = re.sub(r'^Abstract\s*[:\-]?\s*', '', abstract, flags=re.IGNORECASE)
        
        # Ensure it starts with a capital letter
        if abstract and abstract[0].islower():
            abstract = abstract[0].upper() + abstract[1:]
        
        # Truncate if too long
        if len(abstract) > 2000:
            abstract = abstract[:2000] + "..."
        
        return abstract.strip()
    
    def _post_process_conclusion(self, conclusion: str) -> str:
        """Post-process conclusion text"""
        # Remove "Conclusion" header if present
        conclusion = re.sub(r'^Conclusion(s?)\s*[:\-]?\s*', '', conclusion, flags=re.IGNORECASE)
        
        # Ensure it starts properly
        if conclusion and conclusion[0].islower():
            conclusion = conclusion[0].upper() + conclusion[1:]
        
        # Truncate if too long
        if len(conclusion) > 1500:
            conclusion = conclusion[:1500] + "..."
        
        return conclusion.strip()
    
    def extract_full_text(self, pdf_path: str) -> str:
        """
        Extract all text from PDF
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Full text
        """
        pages = self.extract_text_with_bbox(pdf_path)
        text = "\n".join([p['text'] for p in pages])
        
        # Clean the text
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n+', '\n', text)
        
        return text.strip()