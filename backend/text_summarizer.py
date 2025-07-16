"""
Text Summarization Service for Regulatory Circulars
Uses AI models to generate clean, concise summaries from cluttered text
"""

import re
import nltk
from typing import Optional, List
import logging

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
from collections import Counter
import heapq

class TextSummarizer:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        if not text:
            return ""
        
        # Remove excessive whitespace and newlines
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,;:!?()-]', ' ', text)
        
        # Remove repeated words (common in regulatory text)
        words = text.split()
        cleaned_words = []
        prev_word = ""
        for word in words:
            if word.lower() != prev_word.lower():
                cleaned_words.append(word)
            prev_word = word
        
        return ' '.join(cleaned_words).strip()
    
    def extract_key_sentences(self, text: str, max_sentences: int = 3) -> List[str]:
        """Extract key sentences using frequency-based scoring"""
        if not text or len(text.strip()) < 50:
            return [text] if text else []
        
        # Clean the text
        cleaned_text = self.clean_text(text)
        
        # Tokenize into sentences
        sentences = sent_tokenize(cleaned_text)
        if len(sentences) <= max_sentences:
            return sentences
        
        # Calculate word frequencies
        words = word_tokenize(cleaned_text.lower())
        words = [word for word in words if word.isalnum() and word not in self.stop_words]
        word_freq = Counter(words)
        
        # Score sentences based on word frequencies
        sentence_scores = {}
        for sentence in sentences:
            words_in_sentence = word_tokenize(sentence.lower())
            words_in_sentence = [word for word in words_in_sentence if word.isalnum()]
            
            score = 0
            word_count = 0
            for word in words_in_sentence:
                if word in word_freq:
                    score += word_freq[word]
                    word_count += 1
            
            if word_count > 0:
                sentence_scores[sentence] = score / word_count
        
        # Get top sentences
        top_sentences = heapq.nlargest(max_sentences, sentence_scores.items(), key=lambda x: x[1])
        
        # Return sentences in original order
        result = []
        for sentence in sentences:
            if any(sentence == top_sent[0] for top_sent in top_sentences):
                result.append(sentence)
                if len(result) >= max_sentences:
                    break
        
        return result
    
    def summarize_severity_content(self, content: str) -> str:
        """Generate a clean summary for severity section"""
        if not content:
            return "No severity information available."
        
        # Extract key sentences
        key_sentences = self.extract_key_sentences(content, max_sentences=2)
        
        if not key_sentences:
            return "Unable to extract meaningful severity information."
        
        # Join and clean up
        summary = ' '.join(key_sentences)
        
        # Ensure it's not too long
        if len(summary) > 200:
            summary = summary[:197] + "..."
        
        return summary
    
    def summarize_risk_factors(self, content: str) -> List[str]:
        """Extract and summarize key risk factors as bullet points"""
        if not content:
            return ["No risk factors identified."]
        
        # Clean the content
        cleaned_content = self.clean_text(content)
        
        # Look for specific risk patterns
        risk_patterns = [
            r'ensure that ([^.]+)',
            r'shall ([^.]+)',
            r'must ([^.]+)',
            r'required to ([^.]+)',
            r'compliance with ([^.]+)',
            r'arrangements for ([^.]+)',
            r'guidelines on ([^.]+)',
            r'procedures for ([^.]+)'
        ]
        
        risk_factors = []
        for pattern in risk_patterns:
            matches = re.findall(pattern, cleaned_content, re.IGNORECASE)
            for match in matches:
                if len(match.strip()) > 10 and len(match.strip()) < 100:
                    # Clean up the match
                    clean_match = match.strip().capitalize()
                    if not clean_match.endswith('.'):
                        clean_match += '.'
                    risk_factors.append(clean_match)
        
        # If no specific patterns found, extract key sentences
        if not risk_factors:
            key_sentences = self.extract_key_sentences(cleaned_content, max_sentences=4)
            risk_factors = [sentence for sentence in key_sentences if len(sentence) < 150]
        
        # Remove duplicates while preserving order
        unique_factors = []
        seen = set()
        for factor in risk_factors:
            if factor.lower() not in seen:
                unique_factors.append(factor)
                seen.add(factor.lower())
        
        # Limit to top 5 factors
        return unique_factors[:5] if unique_factors else ["No specific risk factors identified."]
    
    def generate_compliance_summary(self, title: str, content: str) -> dict:
        """Generate a comprehensive summary for compliance purposes"""
        
        # Extract key information
        summary_data = {
            'main_summary': self.summarize_severity_content(content),
            'risk_factors': self.summarize_risk_factors(content),
            'key_requirements': self._extract_requirements(content),
            'affected_areas': self._identify_affected_areas(content),
            'urgency_level': self._assess_urgency(content)
        }
        
        return summary_data
    
    def _extract_requirements(self, content: str) -> List[str]:
        """Extract specific compliance requirements"""
        if not content:
            return []
        
        requirement_patterns = [
            r'shall (.*?)(?:\.|;)',
            r'must (.*?)(?:\.|;)',
            r'required to (.*?)(?:\.|;)',
            r'ensure (.*?)(?:\.|;)'
        ]
        
        requirements = []
        for pattern in requirement_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches[:2]:  # Limit to 2 per pattern
                if 10 < len(match.strip()) < 80:
                    requirements.append(match.strip().capitalize())
        
        return requirements[:4]  # Limit to 4 total
    
    def _identify_affected_areas(self, content: str) -> List[str]:
        """Identify business areas affected by the circular"""
        areas = []
        content_lower = content.lower()
        
        area_keywords = {
            'Reporting': ['report', 'reporting', 'disclosure'],
            'Audit': ['audit', 'auditing', 'examination'],
            'Compliance': ['compliance', 'regulatory', 'adherence'],
            'Risk Management': ['risk', 'risk management', 'mitigation'],
            'Operations': ['operations', 'operational', 'process'],
            'Technology': ['system', 'technology', 'software', 'IT'],
            'Customer Service': ['customer', 'client', 'service'],
            'Financial': ['financial', 'capital', 'fund', 'money']
        }
        
        for area, keywords in area_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                areas.append(area)
        
        return areas[:4]  # Limit to 4 areas
    
    def _assess_urgency(self, content: str) -> str:
        """Assess urgency level based on content"""
        content_lower = content.lower()
        
        high_urgency_keywords = ['immediate', 'urgent', 'forthwith', 'asap', 'within 7 days']
        medium_urgency_keywords = ['within 30 days', 'within 15 days', 'timely']
        
        if any(keyword in content_lower for keyword in high_urgency_keywords):
            return 'High'
        elif any(keyword in content_lower for keyword in medium_urgency_keywords):
            return 'Medium'
        else:
            return 'Low'
