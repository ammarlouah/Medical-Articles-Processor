import re
from typing import List

class Summarizer:
    """Summarizer for medical research articles"""
    
    def __init__(self):
        # Medical terminology patterns
        self.key_phrases = [
            'purpose', 'objective', 'aim', 'study design',
            'methods', 'materials', 'patients', 'participants',
            'results', 'findings', 'conclusion', 'clinical implications'
        ]
    
    def summarize_medical_abstract(self, abstract: str) -> str:
        """
        Summarize a medical abstract
        
        Args:
            abstract: Abstract text
            
        Returns:
            Summary
        """
        if not abstract or len(abstract.strip()) < 50:
            return abstract
        
        # Extract key sentences
        sentences = self._split_sentences(abstract)
        
        if len(sentences) <= 3:
            return abstract
        
        # Score sentences based on medical relevance
        scored_sentences = []
        for i, sentence in enumerate(sentences):
            score = self._score_sentence(sentence, i, len(sentences))
            scored_sentences.append((score, sentence))
        
        # Sort by score and take top sentences
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        top_sentences = [s for _, s in scored_sentences[:3]]
        
        # Ensure we include first and last if important
        if sentences[0] not in top_sentences:
            first_score = self._score_sentence(sentences[0], 0, len(sentences))
            if first_score > 0:
                top_sentences.append(sentences[0])
        
        if sentences[-1] not in top_sentences:
            last_score = self._score_sentence(sentences[-1], len(sentences)-1, len(sentences))
            if last_score > 0:
                top_sentences.append(sentences[-1])
        
        # Remove duplicates and reorder
        unique_sentences = []
        for sentence in sentences:
            if sentence in top_sentences and sentence not in unique_sentences:
                unique_sentences.append(sentence)
        
        return ' '.join(unique_sentences)
    
    def summarize_conclusion(self, conclusion: str) -> str:
        """
        Summarize conclusion section
        
        Args:
            conclusion: Conclusion text
            
        Returns:
            Summary
        """
        if not conclusion:
            return conclusion
        
        sentences = self._split_sentences(conclusion)
        
        if len(sentences) <= 2:
            return conclusion
        
        # Conclusions often have key findings at the beginning
        key_sentences = []
        
        # Look for sentences with conclusion indicators
        for sentence in sentences[:5]:  # Usually in first 5 sentences
            sentence_lower = sentence.lower()
            
            # Check for conclusion indicators
            indicators = [
                'in conclusion', 'we conclude', 'our findings show',
                'this study demonstrates', 'the results indicate',
                'therefore', 'thus', 'these results suggest'
            ]
            
            for indicator in indicators:
                if indicator in sentence_lower:
                    key_sentences.append(sentence)
                    break
        
        # If no indicator sentences, take first 2 sentences
        if not key_sentences:
            key_sentences = sentences[:2]
        
        # Add the last sentence if it's different
        if sentences[-1] not in key_sentences:
            key_sentences.append(sentences[-1])
        
        return ' '.join(key_sentences[:3])  # Limit to 3 sentences
    
    def create_comprehensive_summary(self, abstract: str, conclusion: str) -> str:
        """
        Create comprehensive summary from abstract and conclusion
        
        Args:
            abstract: Abstract text
            conclusion: Conclusion text
            
        Returns:
            Comprehensive summary
        """
        if not abstract and not conclusion:
            return "No content available for summarization."
        
        summary_parts = []
        
        # Summarize abstract
        if abstract:
            abstract_summary = self.summarize_medical_abstract(abstract)
            if abstract_summary:
                summary_parts.append(abstract_summary)
        
        # Add conclusion highlights
        if conclusion:
            conclusion_summary = self.summarize_conclusion(conclusion)
            if conclusion_summary and conclusion_summary not in ' '.join(summary_parts):
                # Avoid repetition
                if not any(conclusion_summary in part for part in summary_parts):
                    summary_parts.append(conclusion_summary)
        
        if not summary_parts:
            return "Unable to generate summary from available content."
        
        # Combine and clean
        full_summary = ' '.join(summary_parts)
        
        # Remove redundant phrases
        full_summary = re.sub(r'\s+', ' ', full_summary)
        full_summary = re.sub(r'\.{2,}', '.', full_summary)
        
        # Ensure proper ending
        if not full_summary.endswith('.'):
            full_summary += '.'
        
        return full_summary
    
    def _split_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        # Handle common abbreviations
        text = re.sub(r'([A-Z])\.', r'\1@', text)  # Replace A. with A@
        
        # Split sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        # Restore abbreviations
        sentences = [s.replace('@', '.') for s in sentences]
        
        # Clean sentences
        cleaned = []
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and len(sentence.split()) >= 3:  # At least 3 words
                cleaned.append(sentence)
        
        return cleaned
    
    def _score_sentence(self, sentence: str, position: int, total_sentences: int) -> float:
        """
        Score a sentence for importance
        
        Args:
            sentence: Sentence to score
            position: Position in text
            total_sentences: Total number of sentences
            
        Returns:
            Score
        """
        score = 0.0
        sentence_lower = sentence.lower()
        
        # Position scoring
        if position == 0:
            score += 3.0  # First sentence
        elif position == total_sentences - 1:
            score += 2.0  # Last sentence
        elif position < 3:
            score += 1.5  # Early sentences
        
        # Content scoring
        for phrase in self.key_phrases:
            if phrase in sentence_lower:
                score += 2.0
        
        # Numerical data scoring
        if re.search(r'\b\d+(?:\.\d+)?\b', sentence):
            score += 1.0
        
        # Comparison/scoring words
        comparison_words = ['significant', 'important', 'major', 'key', 'primary']
        for word in comparison_words:
            if word in sentence_lower:
                score += 1.5
        
        # Length penalty/benefit
        word_count = len(sentence.split())
        if 10 <= word_count <= 30:
            score += 1.0
        elif word_count > 50:
            score -= 1.0
        
        return score