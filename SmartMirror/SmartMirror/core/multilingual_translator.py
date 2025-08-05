"""
Advanced multilingual translation and cross-language processing
"""
import logging
from typing import Dict, List, Any, Optional
import re

logger = logging.getLogger(__name__)

class MultilingualTranslator:
    """Advanced multilingual translation and language processing"""
    
    def __init__(self):
        self.translator = None
        self._initialize_translator()
        
        # Language mappings
        self.language_names = {
            'en': 'English', 'es': 'Spanish', 'fr': 'French', 'de': 'German',
            'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian', 'zh': 'Chinese',
            'ja': 'Japanese', 'ko': 'Korean', 'ar': 'Arabic', 'hi': 'Hindi',
            'th': 'Thai', 'vi': 'Vietnamese', 'tr': 'Turkish', 'pl': 'Polish',
            'nl': 'Dutch', 'sv': 'Swedish', 'no': 'Norwegian', 'da': 'Danish',
            'fi': 'Finnish', 'cs': 'Czech', 'hu': 'Hungarian', 'ro': 'Romanian',
            'bg': 'Bulgarian', 'hr': 'Croatian', 'sk': 'Slovak', 'sl': 'Slovenian',
            'et': 'Estonian', 'lv': 'Latvian', 'lt': 'Lithuanian', 'mt': 'Maltese',
            'el': 'Greek', 'cy': 'Welsh', 'ga': 'Irish', 'sq': 'Albanian',
            'mk': 'Macedonian', 'sr': 'Serbian', 'bs': 'Bosnian', 'hr': 'Croatian',
            'uk': 'Ukrainian', 'be': 'Belarusian', 'hy': 'Armenian', 'ka': 'Georgian',
            'az': 'Azerbaijani', 'kk': 'Kazakh', 'ky': 'Kyrgyz', 'uz': 'Uzbek',
            'tg': 'Tajik', 'mn': 'Mongolian', 'my': 'Myanmar', 'km': 'Khmer',
            'lo': 'Lao', 'ne': 'Nepali', 'si': 'Sinhala', 'ta': 'Tamil',
            'te': 'Telugu', 'kn': 'Kannada', 'ml': 'Malayalam', 'bn': 'Bengali',
            'gu': 'Gujarati', 'pa': 'Punjabi', 'or': 'Odia', 'as': 'Assamese',
            'mr': 'Marathi', 'ur': 'Urdu', 'fa': 'Persian', 'ps': 'Pashto',
            'he': 'Hebrew', 'yi': 'Yiddish', 'am': 'Amharic', 'ti': 'Tigrinya',
            'sw': 'Swahili', 'zu': 'Zulu', 'af': 'Afrikaans', 'ig': 'Igbo',
            'yo': 'Yoruba', 'ha': 'Hausa'
        }
        
        # Script detection patterns
        self.script_patterns = {
            'latin': r'[a-zA-Z]',
            'cyrillic': r'[а-яё]',
            'arabic': r'[\u0600-\u06FF]',
            'chinese': r'[\u4e00-\u9fff]',
            'japanese': r'[\u3040-\u309f\u30a0-\u30ff]',
            'korean': r'[\uac00-\ud7af]',
            'thai': r'[\u0e00-\u0e7f]',
            'hindi': r'[\u0900-\u097f]',
            'bengali': r'[\u0980-\u09ff]',
            'tamil': r'[\u0b80-\u0bff]',
            'telugu': r'[\u0c00-\u0c7f]',
            'kannada': r'[\u0c80-\u0cff]',
            'malayalam': r'[\u0d00-\u0d7f]',
            'gujarati': r'[\u0a80-\u0aff]',
            'punjabi': r'[\u0a00-\u0a7f]',
            'oriya': r'[\u0b00-\u0b7f]',
            'hebrew': r'[\u0590-\u05ff]',
            'greek': r'[\u0370-\u03ff]',
            'armenian': r'[\u0530-\u058f]',
            'georgian': r'[\u10a0-\u10ff]'
        }
    
    def _initialize_translator(self):
        """Initialize translation service"""
        try:
            from googletrans import Translator
            self.translator = Translator()
            logger.info("Google Translator initialized successfully")
        except ImportError:
            logger.warning("googletrans not available, translation features disabled")
            self.translator = None
        except Exception as e:
            logger.warning(f"Translation service initialization failed: {str(e)}")
            self.translator = None
    
    def detect_script_type(self, text: str) -> Dict[str, Any]:
        """Detect the script type(s) used in text"""
        script_counts = {}
        total_chars = 0
        
        for script, pattern in self.script_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            count = len(matches)
            if count > 0:
                script_counts[script] = count
                total_chars += count
        
        # Calculate percentages
        script_percentages = {}
        if total_chars > 0:
            for script, count in script_counts.items():
                script_percentages[script] = round((count / total_chars) * 100, 2)
        
        # Determine primary script
        primary_script = max(script_percentages.items(), 
                           key=lambda x: x[1])[0] if script_percentages else 'unknown'
        
        return {
            'primary_script': primary_script,
            'script_distribution': script_percentages,
            'is_multilingual': len(script_percentages) > 1,
            'total_script_chars': total_chars
        }
    
    def analyze_language_complexity(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze language complexity across document"""
        languages_detected = set()
        scripts_detected = set()
        mixed_language_blocks = []
        
        for i, block in enumerate(content_blocks):
            if block.get('type') == 'text' and block.get('text'):
                text = block['text']
                
                # Detect script
                script_info = self.detect_script_type(text)
                if script_info['primary_script'] != 'unknown':
                    scripts_detected.add(script_info['primary_script'])
                
                # Check for mixed languages in same block
                if script_info['is_multilingual']:
                    mixed_language_blocks.append({
                        'block_index': i,
                        'text_preview': text[:100] + '...' if len(text) > 100 else text,
                        'scripts': list(script_info['script_distribution'].keys())
                    })
                
                # Add detected languages from block metadata
                if 'language' in block:
                    languages_detected.add(block['language'])
        
        return {
            'unique_languages_count': len(languages_detected),
            'detected_languages': list(languages_detected),
            'unique_scripts_count': len(scripts_detected),
            'detected_scripts': list(scripts_detected),
            'mixed_language_blocks': mixed_language_blocks,
            'complexity_score': self._calculate_complexity_score(
                len(languages_detected), len(scripts_detected), len(mixed_language_blocks)
            ),
            'is_multilingual_document': len(languages_detected) > 1 or len(scripts_detected) > 1
        }
    
    def _calculate_complexity_score(self, lang_count: int, script_count: int, 
                                  mixed_blocks: int) -> float:
        """Calculate language complexity score"""
        # Base score
        score = 1.0
        
        # Add complexity for multiple languages
        if lang_count > 1:
            score += (lang_count - 1) * 0.3
        
        # Add complexity for multiple scripts
        if script_count > 1:
            score += (script_count - 1) * 0.4
        
        # Add complexity for mixed language blocks
        score += mixed_blocks * 0.2
        
        # Cap at 5.0
        return min(5.0, round(score, 2))
    
    def translate_content(self, text: str, target_language: str = 'en', 
                         source_language: str = 'auto') -> Dict[str, Any]:
        """Translate text content"""
        if not self.translator:
            return {
                'translated_text': text,
                'source_language': 'unknown',
                'target_language': target_language,
                'confidence': 0.0,
                'error': 'Translation service not available'
            }
        
        try:
            # Detect source language if auto
            if source_language == 'auto':
                detection = self.translator.detect(text)
                source_language = detection.lang
                confidence = detection.confidence
            else:
                confidence = 1.0
            
            # Translate text
            translation = self.translator.translate(
                text, 
                src=source_language, 
                dest=target_language
            )
            
            return {
                'translated_text': translation.text,
                'source_language': source_language,
                'source_language_name': self.language_names.get(source_language, source_language),
                'target_language': target_language,
                'target_language_name': self.language_names.get(target_language, target_language),
                'confidence': confidence,
                'original_text': text
            }
            
        except Exception as e:
            logger.error(f"Translation failed: {str(e)}")
            return {
                'translated_text': text,
                'source_language': source_language,
                'target_language': target_language,
                'confidence': 0.0,
                'error': str(e),
                'original_text': text
            }
    
    def create_multilingual_summary(self, content_blocks: List[Dict[str, Any]], 
                                   target_languages: List[str] = ['en']) -> Dict[str, Any]:
        """Create summary in multiple languages"""
        # Extract key content
        key_content = []
        for block in content_blocks:
            if block.get('type') == 'text' and block.get('classified_type') in ['heading', 'paragraph']:
                text = block.get('text', '')
                if len(text) > 20:  # Only substantial content
                    key_content.append(text)
        
        if not key_content:
            return {'summaries': {}, 'error': 'No substantial content found'}
        
        # Create summary text
        summary_text = '. '.join(key_content[:5])  # Top 5 content blocks
        if len(summary_text) > 500:
            summary_text = summary_text[:500] + '...'
        
        # Translate to multiple languages
        summaries = {}
        for lang in target_languages:
            translation_result = self.translate_content(summary_text, lang)
            summaries[lang] = {
                'text': translation_result['translated_text'],
                'language_name': self.language_names.get(lang, lang),
                'confidence': translation_result.get('confidence', 0.0)
            }
        
        return {
            'original_summary': summary_text,
            'summaries': summaries,
            'target_languages': target_languages
        }
    
    def generate_language_report(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive language analysis report"""
        # Analyze language complexity
        complexity_analysis = self.analyze_language_complexity(content_blocks)
        
        # Analyze text distribution by language
        language_distribution = {}
        total_text_length = 0
        
        for block in content_blocks:
            if block.get('type') == 'text' and block.get('text'):
                text = block['text']
                text_length = len(text)
                total_text_length += text_length
                
                # Get language from block or detect
                language = block.get('language', 'unknown')
                if language not in language_distribution:
                    language_distribution[language] = {
                        'character_count': 0,
                        'block_count': 0,
                        'sample_text': ''
                    }
                
                language_distribution[language]['character_count'] += text_length
                language_distribution[language]['block_count'] += 1
                
                # Keep sample text (first 100 chars)
                if not language_distribution[language]['sample_text']:
                    language_distribution[language]['sample_text'] = text[:100]
        
        # Calculate percentages
        for lang_data in language_distribution.values():
            if total_text_length > 0:
                lang_data['percentage'] = round(
                    (lang_data['character_count'] / total_text_length) * 100, 2
                )
            else:
                lang_data['percentage'] = 0.0
        
        # Generate recommendations
        recommendations = self._generate_language_recommendations(
            complexity_analysis, language_distribution
        )
        
        return {
            'complexity_analysis': complexity_analysis,
            'language_distribution': language_distribution,
            'total_text_length': total_text_length,
            'recommendations': recommendations,
            'processing_quality': self._assess_processing_quality(complexity_analysis)
        }
    
    def _generate_language_recommendations(self, complexity_analysis: Dict[str, Any], 
                                         language_distribution: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on language analysis"""
        recommendations = []
        
        if complexity_analysis['is_multilingual_document']:
            recommendations.append(
                "Document contains multiple languages - consider using language-specific OCR models for better accuracy"
            )
        
        if complexity_analysis['complexity_score'] > 3.0:
            recommendations.append(
                "High language complexity detected - manual review recommended for critical content"
            )
        
        if len(complexity_analysis['mixed_language_blocks']) > 0:
            recommendations.append(
                f"Found {len(complexity_analysis['mixed_language_blocks'])} blocks with mixed languages - "
                "these may require special handling"
            )
        
        # Check for low-resource languages
        scripts = complexity_analysis['detected_scripts']
        if any(script in ['thai', 'myanmar', 'khmer', 'lao'] for script in scripts):
            recommendations.append(
                "Document contains low-resource language scripts - consider specialized OCR engines"
            )
        
        if 'arabic' in scripts or 'hebrew' in scripts:
            recommendations.append(
                "Right-to-left text detected - ensure proper text direction handling"
            )
        
        return recommendations
    
    def _assess_processing_quality(self, complexity_analysis: Dict[str, Any]) -> str:
        """Assess expected processing quality based on language complexity"""
        score = complexity_analysis['complexity_score']
        
        if score <= 1.5:
            return "Excellent - Single language, high accuracy expected"
        elif score <= 2.5:
            return "Good - Minor multilingual complexity, good accuracy expected"
        elif score <= 3.5:
            return "Fair - Moderate complexity, manual review recommended"
        elif score <= 4.5:
            return "Challenging - High complexity, extensive review needed"
        else:
            return "Very Challenging - Extreme complexity, specialized tools recommended"
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.language_names.copy()
    
    def get_language_name(self, language_code: str) -> str:
        """Get full language name from code"""
        return self.language_names.get(language_code, language_code)