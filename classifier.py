"""
Classifier specifically for medical orthopedic articles
"""

import re
from typing import List, Dict, Set

class MedicalArticleClassifier:
    """Classifier for orthopedic medical articles"""
    
    def __init__(self):
        # Anatomical regions
        self.region_patterns = {
            "tibial plateau": [
                r"tibial\s+plateau",
                r"plateau\s+tibial",
                r"TP\b",
                r"PL\b",
                r"tibial\s+plate",
                r"proximal\s+tibia"
            ],
            "pelvis": [
                r"\bpelvis\b",
                r"\bpelvic\b",
                r"\bacetabular\b",
                r"\bacetabulum\b"
            ],
            "radius": [
                r"\bradius\b",
                r"distal\s+radius",
                r"radial\s+fracture"
            ]
        }
        
        # Common fracture types in orthopedic literature
        self.common_fractures = [
            "tibial plateau fracture",
            "posterolateral tibial plateau fracture",
            "bicondylar tibial plateau fracture",
            "Schatzker type I fracture",
            "Schatzker type II fracture",
            "Schatzker type III fracture",
            "Schatzker type IV fracture",
            "Schatzker type V fracture",
            "Schatzker type VI fracture",
            "depression fracture",
            "split fracture",
            "comminuted fracture",
            "open fracture",
            "closed fracture",
            "intra-articular fracture"
        ]
    
    def classify_region(self, text: str) -> List[str]:
        """
        Classify anatomical region
        
        Args:
            text: Article text
            
        Returns:
            List of regions
        """
        text_lower = text.lower()
        regions = []
        
        for region, patterns in self.region_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                if matches:
                    # Check frequency and context
                    if len(matches) >= 2:  # Appears multiple times
                        # Check if it's the main topic (not just a passing mention)
                        sentences = re.split(r'[.!?]', text_lower)
                        fracture_sentences = [s for s in sentences if 'fracture' in s]
                        
                        for sentence in fracture_sentences:
                            if re.search(pattern, sentence, re.IGNORECASE):
                                if region not in regions:
                                    regions.append(region)
                                break
        
        return regions
    
    def extract_fracture_types(self, text: str) -> List[str]:
        """
        Extract specific fracture types
        
        Args:
            text: Article text
            
        Returns:
            List of fracture types
        """
        found_types = set()
        text_lower = text.lower()
        
        # Look for specific fracture types
        for ftype in self.common_fractures:
            pattern = r'\b' + re.escape(ftype.lower()) + r'\b'
            if re.search(pattern, text_lower):
                found_types.add(ftype)
        
        # Look for Schatzker classification specifically
        schatzker_patterns = [
            r'Schatzker\s+(?:type\s+)?(I{1,3}|IV|V|VI)',
            r'Type\s+(I{1,3}|IV|V|VI)\s+(?:fracture|injury)'
        ]
        
        for pattern in schatzker_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                found_types.add(f"Schatzker type {match} fracture")
        
        # Look for fracture patterns in the title or abstract
        title_abstract = self._extract_title_abstract(text)
        
        # Special patterns like MSDF, LSDF
        special_patterns = [
            (r'\bMSDF\b', "mild slope-type depression fracture"),
            (r'\bLSDF\b', "local sink hole-type depression fracture"),
            (r'mild\s+slope-type\s+depression', "mild slope-type depression fracture"),
            (r'local\s+sink\s+hole-type\s+depression', "local sink hole-type depression fracture")
        ]
        
        for pattern, description in special_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                found_types.add(description)
        
        return list(found_types)
    
    def extract_localizations(self, text: str) -> List[str]:
        """
        Extract anatomical localizations
        
        Args:
            text: Article text
            
        Returns:
            List of localizations
        """
        localizations = set()
        
        # Anatomical terms that often indicate localization
        anatomical_terms = {
            "posterolateral": ["posterolateral", "posterior lateral"],
            "posterior": ["posterior", "dorsal"],
            "anterior": ["anterior", "ventral"],
            "lateral": ["lateral", "outer"],
            "medial": ["medial", "inner"],
            "proximal": ["proximal", "upper"],
            "distal": ["distal", "lower"],
            "central": ["central", "middle"]
        }
        
        # Find sentences with fracture mentions
        sentences = re.split(r'[.!?]', text)
        
        for sentence in sentences:
            if 'fracture' in sentence.lower():
                # Check for anatomical terms in context
                for category, terms in anatomical_terms.items():
                    for term in terms:
                        if re.search(r'\b' + term + r'\b', sentence, re.IGNORECASE):
                            # Get 2-3 words around the term
                            words = sentence.lower().split()
                            for i, word in enumerate(words):
                                if term.lower() in word:
                                    # Extract context
                                    start = max(0, i - 2)
                                    end = min(len(words), i + 3)
                                    context = ' '.join(words[start:end])
                                    
                                    # Check if fracture is in context
                                    if 'fracture' in context:
                                        # Add the specific localization
                                        pattern = r'(\w+\s+)?' + re.escape(term) + r'(\s+\w+)?'
                                        match = re.search(pattern, sentence, re.IGNORECASE)
                                        if match:
                                            localization = match.group(0).strip()
                                            if len(localization.split()) <= 3:  # Avoid too long phrases
                                                localizations.add(localization)
        
        # Add common specific localizations
        common_localizations = [
            "posterolateral tibial plateau",
            "medial condyle",
            "lateral condyle",
            "tibial plateau",
            "proximal tibia"
        ]
        
        for loc in common_localizations:
            if loc.lower() in text.lower():
                localizations.add(loc)
        
        return list(localizations)[:10]  # Limit to 10
    
    def _extract_title_abstract(self, text: str) -> str:
        """
        Extract title and abstract portion
        
        Args:
            text: Full text
            
        Returns:
            Title and abstract text
        """
        # Get first 1000 characters (likely contains title and abstract)
        first_part = text[:1000]
        
        # Try to find abstract end
        abstract_end_markers = ['Introduction', 'Background', 'METHODS', '1.', 'Keywords']
        
        for marker in abstract_end_markers:
            marker_pos = first_part.find(marker)
            if marker_pos > 100:  # Valid position
                return first_part[:marker_pos]
        
        return first_part
    
    def classify_article(self, text: str) -> Dict[str, List[str]]:
        """
        Complete classification of article
        
        Args:
            text: Article text
            
        Returns:
            Classification dictionary
        """
        return {
            "region": self.classify_region(text),
            "fracture_type": self.extract_fracture_types(text),
            "localisation": self.extract_localizations(text)
        }