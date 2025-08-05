"""
AI-powered document summarization and insights generation
"""
import re
from typing import Dict, List, Any, Optional
import logging
from collections import Counter
import textstat

logger = logging.getLogger(__name__)

class AISummarizer:
    """Advanced AI summarizer for document content"""
    
    def __init__(self):
        self.summary_length_ratios = {
            'short': 0.1,
            'medium': 0.3,
            'long': 0.5
        }
    
    def generate_summary(self, content_blocks: List[Dict[str, Any]], 
                        summary_type: str = 'medium') -> Dict[str, Any]:
        """Generate AI-powered summary of document content"""
        try:
            # Extract all text content
            all_text = self._extract_text_from_blocks(content_blocks)
            
            if not all_text.strip():
                return {
                    'summary': 'No textual content found for summarization.',
                    'key_points': [],
                    'statistics': {},
                    'readability': {}
                }
            
            # Analyze content
            statistics = self._analyze_text_statistics(all_text)
            readability = self._analyze_readability(all_text)
            
            # Generate summary
            summary = self._generate_extractive_summary(all_text, summary_type)
            key_points = self._extract_key_points(content_blocks)
            
            return {
                'summary': summary,
                'key_points': key_points,
                'statistics': statistics,
                'readability': readability,
                'sentiment': self._analyze_sentiment(all_text),
                'topics': self._extract_topics(all_text)
            }
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return {
                'summary': f'Summary generation failed: {str(e)}',
                'key_points': [],
                'statistics': {},
                'readability': {},
                'error': str(e)
            }
    
    def _extract_text_from_blocks(self, content_blocks: List[Dict[str, Any]]) -> str:
        """Extract all text content from content blocks"""
        text_parts = []
        
        for block in content_blocks:
            if block.get('type') == 'text' and block.get('text'):
                text_parts.append(block['text'])
            elif block.get('type') == 'table' and block.get('data'):
                # Extract text from table data
                table_text = self._extract_table_text(block['data'])
                if table_text:
                    text_parts.append(table_text)
        
        return '\n\n'.join(text_parts)
    
    def _extract_table_text(self, table_data: List[List[str]]) -> str:
        """Extract readable text from table data"""
        try:
            if not table_data:
                return ""
            
            text_parts = []
            for row in table_data:
                if row:
                    row_text = ' | '.join(str(cell) for cell in row if cell)
                    if row_text.strip():
                        text_parts.append(row_text)
            
            return '\n'.join(text_parts)
        except:
            return ""
    
    def _analyze_text_statistics(self, text: str) -> Dict[str, Any]:
        """Analyze basic text statistics"""
        sentences = self._split_sentences(text)
        words = text.split()
        
        # Count different elements
        word_count = len(words)
        sentence_count = len(sentences)
        paragraph_count = len([p for p in text.split('\n\n') if p.strip()])
        char_count = len(text)
        char_count_no_spaces = len(text.replace(' ', ''))
        
        # Calculate averages
        avg_words_per_sentence = word_count / max(sentence_count, 1)
        avg_chars_per_word = char_count_no_spaces / max(word_count, 1)
        
        # Most common words (excluding common stop words)
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 
                     'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
        
        filtered_words = [word.lower().strip('.,!?;:"()[]{}') 
                         for word in words 
                         if word.lower() not in stop_words and len(word) > 2]
        
        most_common_words = Counter(filtered_words).most_common(10)
        
        return {
            'word_count': word_count,
            'sentence_count': sentence_count,
            'paragraph_count': paragraph_count,
            'character_count': char_count,
            'character_count_no_spaces': char_count_no_spaces,
            'average_words_per_sentence': round(avg_words_per_sentence, 2),
            'average_characters_per_word': round(avg_chars_per_word, 2),
            'most_common_words': most_common_words
        }
    
    def _analyze_readability(self, text: str) -> Dict[str, Any]:
        """Analyze text readability using various metrics"""
        try:
            return {
                'flesch_reading_ease': round(textstat.flesch_reading_ease(text), 2),
                'flesch_kincaid_grade': round(textstat.flesch_kincaid_grade(text), 2),
                'gunning_fog': round(textstat.gunning_fog(text), 2),
                'automated_readability_index': round(textstat.automated_readability_index(text), 2),
                'coleman_liau_index': round(textstat.coleman_liau_index(text), 2),
                'reading_level': self._get_reading_level(textstat.flesch_reading_ease(text))
            }
        except Exception as e:
            logger.warning(f"Readability analysis failed: {str(e)}")
            return {
                'flesch_reading_ease': 'N/A',
                'flesch_kincaid_grade': 'N/A',
                'gunning_fog': 'N/A',
                'automated_readability_index': 'N/A',
                'coleman_liau_index': 'N/A',
                'reading_level': 'Unknown'
            }
    
    def _get_reading_level(self, flesch_score: float) -> str:
        """Convert Flesch reading ease score to reading level"""
        if flesch_score >= 90:
            return "Very Easy (5th grade)"
        elif flesch_score >= 80:
            return "Easy (6th grade)"
        elif flesch_score >= 70:
            return "Fairly Easy (7th grade)"
        elif flesch_score >= 60:
            return "Standard (8th-9th grade)"
        elif flesch_score >= 50:
            return "Fairly Difficult (10th-12th grade)"
        elif flesch_score >= 30:
            return "Difficult (College level)"
        else:
            return "Very Difficult (Graduate level)"
    
    def _generate_extractive_summary(self, text: str, summary_type: str) -> str:
        """Generate extractive summary by selecting key sentences"""
        sentences = self._split_sentences(text)
        
        if len(sentences) <= 3:
            return text
        
        # Calculate target length
        ratio = self.summary_length_ratios.get(summary_type, 0.3)
        target_sentences = max(1, int(len(sentences) * ratio))
        
        # Score sentences based on various factors
        sentence_scores = self._score_sentences(sentences, text)
        
        # Select top sentences
        top_sentences = sorted(sentence_scores.items(), 
                             key=lambda x: x[1], reverse=True)[:target_sentences]
        
        # Sort by original order
        selected_sentences = sorted([sent for sent, score in top_sentences],
                                  key=lambda x: sentences.index(x))
        
        return ' '.join(selected_sentences)
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
    
    def _score_sentences(self, sentences: List[str], full_text: str) -> Dict[str, float]:
        """Score sentences for importance"""
        word_freq = self._calculate_word_frequencies(full_text)
        sentence_scores = {}
        
        for sentence in sentences:
            words = sentence.lower().split()
            score = 0
            
            # Score based on word frequencies
            for word in words:
                if word in word_freq:
                    score += word_freq[word]
            
            # Normalize by sentence length
            if len(words) > 0:
                score = score / len(words)
            
            # Bonus for sentences with numbers (often important facts)
            if re.search(r'\d+', sentence):
                score *= 1.2
            
            # Bonus for sentences at the beginning of document
            position_bonus = 1.0 - (sentences.index(sentence) / len(sentences)) * 0.3
            score *= position_bonus
            
            sentence_scores[sentence] = score
        
        return sentence_scores
    
    def _calculate_word_frequencies(self, text: str) -> Dict[str, float]:
        """Calculate word frequencies for scoring"""
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 
                     'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were',
                     'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she',
                     'it', 'we', 'they', 'have', 'has', 'had', 'will', 'would'}
        
        filtered_words = [word for word in words 
                         if word not in stop_words and len(word) > 2]
        
        word_count = Counter(filtered_words)
        total_words = len(filtered_words)
        
        # Normalize frequencies
        word_freq = {word: count / total_words 
                    for word, count in word_count.items()}
        
        return word_freq
    
    def _extract_key_points(self, content_blocks: List[Dict[str, Any]]) -> List[str]:
        """Extract key points from content blocks"""
        key_points = []
        
        for block in content_blocks:
            if block.get('type') == 'text':
                classified_type = block.get('classified_type', '')
                text = block.get('text', '')
                
                # Extract headings as key points
                if classified_type == 'heading' and text:
                    key_points.append(f"📍 {text}")
                
                # Extract list items as key points
                elif classified_type == 'list_item' and text:
                    cleaned_text = re.sub(r'^[-•·]\s*', '', text)
                    key_points.append(f"• {cleaned_text}")
                
                # Extract sentences with important keywords
                elif 'important' in text.lower() or 'key' in text.lower() or \
                     'conclusion' in text.lower() or 'summary' in text.lower():
                    sentences = self._split_sentences(text)
                    for sentence in sentences[:2]:  # Take first 2 sentences
                        if len(sentence) > 20:
                            key_points.append(f"🔑 {sentence}")
        
        return key_points[:10]  # Limit to 10 key points
    
    def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Simple sentiment analysis"""
        positive_words = ['good', 'great', 'excellent', 'positive', 'success', 
                         'achieve', 'improve', 'benefit', 'advantage', 'effective']
        negative_words = ['bad', 'poor', 'negative', 'fail', 'problem', 
                         'issue', 'difficult', 'challenge', 'disadvantage']
        
        words = re.findall(r'\b\w+\b', text.lower())
        
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        
        total_sentiment_words = positive_count + negative_count
        
        if total_sentiment_words == 0:
            sentiment = 'neutral'
            confidence = 0.5
        else:
            sentiment_score = (positive_count - negative_count) / total_sentiment_words
            if sentiment_score > 0.1:
                sentiment = 'positive'
                confidence = min(0.8, 0.5 + abs(sentiment_score))
            elif sentiment_score < -0.1:
                sentiment = 'negative'
                confidence = min(0.8, 0.5 + abs(sentiment_score))
            else:
                sentiment = 'neutral'
                confidence = 0.6
        
        return {
            'sentiment': sentiment,
            'confidence': round(confidence, 2),
            'positive_indicators': positive_count,
            'negative_indicators': negative_count
        }
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract main topics from text using keyword analysis"""
        # Simple topic extraction based on noun phrases and frequency
        words = re.findall(r'\b[A-Z][a-z]+\b|\b[a-z]{4,}\b', text)
        
        # Filter out common words
        stop_words = {'this', 'that', 'with', 'from', 'they', 'been', 'have', 
                     'were', 'said', 'each', 'which', 'their', 'time', 'will'}
        
        filtered_words = [word.lower() for word in words 
                         if word.lower() not in stop_words and len(word) > 3]
        
        word_freq = Counter(filtered_words)
        
        # Get top topics
        topics = [word.title() for word, count in word_freq.most_common(8) 
                 if count > 1]
        
        return topics