"""
Main processor
"""

import os
import json
import re
from typing import Dict, List
from pdf_processor import PDFProcessor
from classifier import MedicalArticleClassifier
from summarizer import Summarizer

class MedicalPDFProcessor:
    """Main processor for medical PDFs"""
    
    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.classifier = MedicalArticleClassifier()
        self.summarizer = Summarizer()
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """
        Process a medical research PDF
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Processed information
        """
        print(f"Processing medical PDF: {os.path.basename(pdf_path)}")
        
        # Step 1: Extract abstract and conclusion
        print("  Extracting abstract and conclusion...")
        abstract, conclusion = self.pdf_processor.extract_abstract_and_conclusion(pdf_path)
        
        # Step 2: Extract full text for classification
        print("  Extracting full text for classification...")
        full_text = self.pdf_processor.extract_full_text(pdf_path)
        
        # Step 3: Classify article
        print("  Classifying article...")
        classification = self.classifier.classify_article(full_text)
        
        # Step 4: Generate summary
        print("  Generating summary...")
        summary = self.summarizer.create_comprehensive_summary(abstract, conclusion)
        
        # Step 5: Clean and format results
        result = {
            "filename": os.path.basename(pdf_path),
            "region": self._clean_list(classification["region"]),
            "fracture_type": self._clean_fracture_types(classification["fracture_type"]),
            "localisation": self._clean_list(classification["localisation"]),
            "abstract": self._truncate_text(abstract, 2000),
            "conclusion": self._truncate_text(conclusion, 1500),
            "summary": summary
        }
        
        print("  Processing complete!")
        return result
    
    def _clean_list(self, items: List[str]) -> List[str]:
        """Clean list items"""
        if not items:
            return []
        
        # Remove duplicates while preserving order
        seen = set()
        cleaned = []
        for item in items:
            if item and item not in seen:
                seen.add(item)
                cleaned.append(item)
        
        return cleaned
    
    def _clean_fracture_types(self, fracture_types: List[str]) -> List[str]:
        """Clean fracture types list"""
        cleaned = self._clean_list(fracture_types)
        
        # Sort by importance (Schatzker types first, then others)
        schatzker_types = [ft for ft in cleaned if 'schatzker' in ft.lower()]
        other_types = [ft for ft in cleaned if 'schatzker' not in ft.lower()]
        
        # Sort Schatzker types numerically
        schatzker_types.sort(key=lambda x: self._extract_schatzker_number(x))
        
        return schatzker_types + other_types[:7]  # Limit to reasonable number
    
    def _extract_schatzker_number(self, fracture_type: str) -> int:
        """Extract Schatzker type number for sorting"""
        match = re.search(r'type\s+([IVXLCDM]+)', fracture_type, re.IGNORECASE)
        if match:
            roman = match.group(1)
            # Convert Roman to Arabic for sorting
            roman_dict = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6}
            return roman_dict.get(roman, 99)
        return 99
    
    def _truncate_text(self, text: str, max_length: int) -> str:
        """Truncate text to maximum length"""
        if not text:
            return ""
        
        if len(text) <= max_length:
            return text
        
        # Truncate at sentence boundary if possible
        truncated = text[:max_length]
        last_period = truncated.rfind('.')
        
        if last_period > max_length * 0.8:  # If we have a reasonable sentence end
            return truncated[:last_period + 1]
        
        return truncated + "..."
    
    def process_folder(self, folder_path: str) -> List[Dict]:
        """
        Process all PDFs in a folder
        
        Args:
            folder_path: Path to folder
            
        Returns:
            List of processed results
        """
        results = []
        
        # Get all PDF files
        pdf_files = [f for f in os.listdir(folder_path) 
                    if f.lower().endswith('.pdf')]
        
        print(f"Found {len(pdf_files)} PDF files in {folder_path}")
        
        for pdf_file in pdf_files:
            try:
                pdf_path = os.path.join(folder_path, pdf_file)
                result = self.process_pdf(pdf_path)
                results.append(result)
                print(f"  ✓ Successfully processed: {pdf_file}\n")
                
            except Exception as e:
                print(f"  ✗ Failed to process {pdf_file}: {e}\n")
        
        return results
    
    def save_results(self, results: List[Dict], output_file: str):
        """
        Save results to JSON file
        
        Args:
            results: List of results
            output_file: Output file path
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to {output_file}")