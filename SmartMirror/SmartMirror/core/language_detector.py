import logging
from typing import Dict, List, Set, Any
import re
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LanguageDetector:
    """Advanced multi-language and script detection"""
    
    def __init__(self):
        self.initialized = False
        self._initialize_detectors()
    
    def _initialize_detectors(self):
        """Initialize language detection libraries"""
        try:
            # Initialize langdetect
            try:
                from langdetect import detect, detect_langs, LangDetectException
                from langdetect.lang_detect_exception import LangDetectException
                self.langdetect_available = True
                logger.info("langdetect initialized successfully")
            except ImportError:
                logger.warning("langdetect not available")
                self.langdetect_available = False
            
            # Skip polyglot due to complex dependencies
            self.polyglot_available = False
            logger.info("polyglot disabled for compatibility")
            
            # Initialize script detection patterns
            self._initialize_script_patterns()
            
            self.initialized = True
            
        except Exception as e:
            logger.error(f"Error initializing language detector: {str(e)}")
            self.initialized = False
    
    def _initialize_script_patterns(self):
        """Initialize Unicode script detection patterns"""
        self.script_patterns = {
            'latin': re.compile(r'[\u0000-\u007F\u0080-\u00FF\u0100-\u017F\u0180-\u024F\u1E00-\u1EFF]+'),
            'arabic': re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+'),
            'chinese': re.compile(r'[\u4E00-\u9FFF\u3400-\u4DBF\uF900-\uFAFF]+'),
            'japanese': re.compile(r'[\u3040-\u309F\u30A0-\u30FF\u31F0-\u31FF]+'),
            'korean': re.compile(r'[\uAC00-\uD7AF\u1100-\u11FF\u3130-\u318F]+'),
            'hindi': re.compile(r'[\u0900-\u097F]+'),
            'thai': re.compile(r'[\u0E00-\u0E7F]+'),
            'greek': re.compile(r'[\u0370-\u03FF\u1F00-\u1FFF]+'),
            'cyrillic': re.compile(r'[\u0400-\u04FF\u0500-\u052F\u2DE0-\u2DFF\uA640-\uA69F]+'),
            'hebrew': re.compile(r'[\u0590-\u05FF]+'),
            'armenian': re.compile(r'[\u0530-\u058F]+'),
            'georgian': re.compile(r'[\u10A0-\u10FF\u2D00-\u2D2F]+'),
        }
        
        # Language-script mappings
        self.language_scripts = {
            'en': 'latin', 'es': 'latin', 'fr': 'latin', 'de': 'latin', 'it': 'latin',
            'pt': 'latin', 'nl': 'latin', 'sv': 'latin', 'no': 'latin', 'da': 'latin',
            'fi': 'latin', 'et': 'latin', 'lv': 'latin', 'lt': 'latin', 'pl': 'latin',
            'cs': 'latin', 'sk': 'latin', 'hu': 'latin', 'ro': 'latin', 'hr': 'latin',
            'sl': 'latin', 'mt': 'latin', 'sq': 'latin', 'eu': 'latin', 'ca': 'latin',
            'gl': 'latin', 'cy': 'latin', 'ga': 'latin', 'is': 'latin', 'tr': 'latin',
            'az': 'latin', 'uz': 'latin', 'tk': 'latin', 'ky': 'latin',
            
            'ar': 'arabic', 'fa': 'arabic', 'ur': 'arabic', 'ps': 'arabic',
            
            'zh': 'chinese', 'zh-cn': 'chinese', 'zh-tw': 'chinese',
            
            'ja': 'japanese',
            
            'ko': 'korean',
            
            'hi': 'hindi', 'bn': 'hindi', 'gu': 'hindi', 'pa': 'hindi',
            'ta': 'hindi', 'te': 'hindi', 'kn': 'hindi', 'ml': 'hindi',
            'or': 'hindi', 'as': 'hindi', 'mr': 'hindi', 'ne': 'hindi',
            
            'th': 'thai',
            
            'el': 'greek',
            
            'ru': 'cyrillic', 'uk': 'cyrillic', 'bg': 'cyrillic', 'sr': 'cyrillic',
            'mk': 'cyrillic', 'be': 'cyrillic', 'mn': 'cyrillic', 'kk': 'cyrillic',
            
            'he': 'hebrew', 'yi': 'hebrew',
            
            'hy': 'armenian',
            
            'ka': 'georgian',
        }
    
    def detect_language(self, text: str) -> Dict[str, Any]:
        """
        Detect language(s) and script(s) in the given text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary containing language detection results
        """
        try:
            if not text or not text.strip():
                return {
                    'languages': [],
                    'primary_language': 'unknown',
                    'scripts': [],
                    'primary_script': 'unknown',
                    'confidence': 0.0,
                    'is_multilingual': False
                }
            
            # Clean text for analysis
            cleaned_text = self._clean_text_for_detection(text)
            
            # Detect scripts first
            script_analysis = self._detect_scripts(cleaned_text)
            
            # Detect languages
            language_analysis = self._detect_languages(cleaned_text)
            
            # Combine results
            result = {
                'languages': language_analysis['languages'],
                'primary_language': language_analysis['primary_language'],
                'language_confidence': language_analysis['confidence'],
                'scripts': script_analysis['scripts'],
                'primary_script': script_analysis['primary_script'],
                'script_distribution': script_analysis['distribution'],
                'confidence': (language_analysis['confidence'] + script_analysis['confidence']) / 2,
                'is_multilingual': len(language_analysis['languages']) > 1,
                'is_multiscript': len(script_analysis['scripts']) > 1,
                'text_length': len(cleaned_text),
                'detection_method': language_analysis.get('method', 'unknown')
            }
            
            # Validate consistency between language and script detection
            result = self._validate_language_script_consistency(result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in language detection: {str(e)}")
            return {
                'languages': [],
                'primary_language': 'unknown',
                'scripts': [],
                'primary_script': 'unknown',
                'confidence': 0.0,
                'is_multilingual': False,
                'error': str(e)
            }
    
    def _clean_text_for_detection(self, text: str) -> str:
        """Clean text for better language detection"""
        try:
            # Remove excessive whitespace
            cleaned = re.sub(r'\s+', ' ', text.strip())
            
            # Remove numbers and special characters for language detection
            # but keep them for script detection
            cleaned = re.sub(r'[^\w\s\u0080-\uFFFF]', ' ', cleaned)
            cleaned = re.sub(r'\d+', ' ', cleaned)
            cleaned = re.sub(r'\s+', ' ', cleaned).strip()
            
            return cleaned
            
        except Exception:
            return text
    
    def _detect_scripts(self, text: str) -> Dict[str, Any]:
        """Detect scripts present in the text"""
        try:
            script_counts = {}
            total_chars = 0
            
            # Count characters by script
            for script_name, pattern in self.script_patterns.items():
                matches = pattern.findall(text)
                if matches:
                    char_count = sum(len(match) for match in matches)
                    if char_count > 0:
                        script_counts[script_name] = char_count
                        total_chars += char_count
            
            if not script_counts:
                return {
                    'scripts': [],
                    'primary_script': 'unknown',
                    'distribution': {},
                    'confidence': 0.0
                }
            
            # Calculate percentages
            distribution = {}
            for script, count in script_counts.items():
                distribution[script] = count / total_chars if total_chars > 0 else 0
            
            # Sort by frequency
            sorted_scripts = sorted(distribution.items(), key=lambda x: x[1], reverse=True)
            
            scripts = [script for script, _ in sorted_scripts if distribution[script] > 0.05]  # 5% threshold
            primary_script = sorted_scripts[0][0] if sorted_scripts else 'unknown'
            
            # Calculate confidence based on clarity of primary script
            confidence = sorted_scripts[0][1] if sorted_scripts else 0.0
            if len(sorted_scripts) > 1:
                confidence -= sorted_scripts[1][1] * 0.5  # Reduce confidence if mixed scripts
            
            return {
                'scripts': scripts,
                'primary_script': primary_script,
                'distribution': distribution,
                'confidence': max(0.0, min(1.0, confidence))
            }
            
        except Exception as e:
            logger.error(f"Error detecting scripts: {str(e)}")
            return {
                'scripts': [],
                'primary_script': 'unknown',
                'distribution': {},
                'confidence': 0.0
            }
    
    def _detect_languages(self, text: str) -> Dict[str, Any]:
        """Detect languages in the text using available libraries"""
        try:
            # Try langdetect first
            if self.langdetect_available:
                return self._detect_with_langdetect(text)
            
            # Try polyglot as backup
            elif self.polyglot_available:
                return self._detect_with_polyglot(text)
            
            # Fallback to simple heuristics
            else:
                return self._detect_with_heuristics(text)
                
        except Exception as e:
            logger.error(f"Error in language detection: {str(e)}")
            return {
                'languages': [],
                'primary_language': 'unknown',
                'confidence': 0.0,
                'method': 'error'
            }
    
    def _detect_with_langdetect(self, text: str) -> Dict[str, Any]:
        """Detect languages using langdetect library"""
        try:
            from langdetect import detect, detect_langs, LangDetectException
            
            if len(text.strip()) < 10:
                return {
                    'languages': [],
                    'primary_language': 'unknown',
                    'confidence': 0.0,
                    'method': 'langdetect_too_short'
                }
            
            # Get detailed language probabilities
            lang_probs = detect_langs(text)
            
            languages = []
            confidences = []
            
            for lang_prob in lang_probs:
                if lang_prob.prob > 0.1:  # 10% threshold
                    languages.append(lang_prob.lang)
                    confidences.append(lang_prob.prob)
            
            primary_language = languages[0] if languages else 'unknown'
            primary_confidence = confidences[0] if confidences else 0.0
            
            return {
                'languages': languages,
                'primary_language': primary_language,
                'confidence': primary_confidence,
                'all_probabilities': [(lp.lang, lp.prob) for lp in lang_probs],
                'method': 'langdetect'
            }
            
        except Exception as e:
            logger.error(f"Error with langdetect: {str(e)}")
            return {
                'languages': [],
                'primary_language': 'unknown',
                'confidence': 0.0,
                'method': 'langdetect_error'
            }
    
    def _detect_with_polyglot(self, text: str) -> Dict[str, Any]:
        """Detect languages using polyglot library"""
        try:
            from polyglot.detect import Detector
            
            detector = Detector(text)
            
            languages = []
            confidences = []
            
            for language in detector.languages:
                if language.confidence > 0.1:  # 10% threshold
                    languages.append(language.code)
                    confidences.append(language.confidence / 100)  # Convert to 0-1 scale
            
            primary_language = languages[0] if languages else 'unknown'
            primary_confidence = confidences[0] if confidences else 0.0
            
            return {
                'languages': languages,
                'primary_language': primary_language,
                'confidence': primary_confidence,
                'method': 'polyglot'
            }
            
        except Exception as e:
            logger.error(f"Error with polyglot: {str(e)}")
            return {
                'languages': [],
                'primary_language': 'unknown',
                'confidence': 0.0,
                'method': 'polyglot_error'
            }
    
    def _detect_with_heuristics(self, text: str) -> Dict[str, Any]:
        """Simple heuristic-based language detection"""
        try:
            # Count character frequencies for common languages
            char_patterns = {
                'en': re.compile(r'[a-zA-Z\s]+'),
                'es': re.compile(r'[a-záéíóúüñA-ZÁÉÍÓÚÜÑ\s]+'),
                'fr': re.compile(r'[a-zàâäéèêëïîôöùûüÿçA-ZÀÂÄÉÈÊËÏÎÔÖÙÛÜŸÇ\s]+'),
                'de': re.compile(r'[a-zäöüßA-ZÄÖÜ\s]+'),
                'ar': re.compile(r'[\u0600-\u06FF\s]+'),
                'zh': re.compile(r'[\u4E00-\u9FFF\s]+'),
                'hi': re.compile(r'[\u0900-\u097F\s]+'),
                'ru': re.compile(r'[\u0400-\u04FF\s]+'),
            }
            
            scores = {}
            total_length = len(text)
            
            for lang, pattern in char_patterns.items():
                matches = pattern.findall(text)
                if matches:
                    match_length = sum(len(match) for match in matches)
                    scores[lang] = match_length / total_length if total_length > 0 else 0
            
            if not scores:
                return {
                    'languages': [],
                    'primary_language': 'unknown',
                    'confidence': 0.0,
                    'method': 'heuristic_no_match'
                }
            
            # Sort by score
            sorted_langs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            
            # Filter languages with significant presence
            languages = [lang for lang, score in sorted_langs if score > 0.1]
            primary_language = sorted_langs[0][0]
            confidence = sorted_langs[0][1]
            
            return {
                'languages': languages,
                'primary_language': primary_language,
                'confidence': confidence,
                'scores': scores,
                'method': 'heuristic'
            }
            
        except Exception as e:
            logger.error(f"Error with heuristic detection: {str(e)}")
            return {
                'languages': [],
                'primary_language': 'unknown',
                'confidence': 0.0,
                'method': 'heuristic_error'
            }
    
    def _validate_language_script_consistency(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate consistency between detected language and script"""
        try:
            primary_language = result.get('primary_language', 'unknown')
            primary_script = result.get('primary_script', 'unknown')
            
            if primary_language == 'unknown' or primary_script == 'unknown':
                return result
            
            # Check if detected language matches the script
            expected_script = self.language_scripts.get(primary_language)
            
            if expected_script and expected_script != primary_script:
                # There's an inconsistency, reduce confidence
                result['confidence'] *= 0.7
                result['consistency_warning'] = f"Language '{primary_language}' typically uses '{expected_script}' script, but '{primary_script}' was detected"
                
                # Try to correct based on script detection
                if primary_script in ['arabic', 'chinese', 'japanese', 'korean', 'hindi', 'thai', 'cyrillic', 'hebrew']:
                    # Script is more reliable for these, update language
                    script_to_lang = {
                        'arabic': 'ar',
                        'chinese': 'zh',
                        'japanese': 'ja',
                        'korean': 'ko',
                        'hindi': 'hi',
                        'thai': 'th',
                        'cyrillic': 'ru',
                        'hebrew': 'he'
                    }
                    
                    if primary_script in script_to_lang:
                        result['primary_language'] = script_to_lang[primary_script]
                        result['languages'] = [script_to_lang[primary_script]]
                        result['correction_applied'] = True
            
            return result
            
        except Exception as e:
            logger.error(f"Error validating language-script consistency: {str(e)}")
            return result
    
    def detect_mixed_language_blocks(self, text: str, block_size: int = 100) -> List[Dict[str, Any]]:
        """Detect language changes within a text by analyzing blocks"""
        try:
            if len(text) < block_size:
                return [self.detect_language(text)]
            
            blocks = []
            words = text.split()
            
            for i in range(0, len(words), block_size):
                block_words = words[i:i + block_size]
                block_text = ' '.join(block_words)
                
                if block_text.strip():
                    block_result = self.detect_language(block_text)
                    block_result['start_word'] = i
                    block_result['end_word'] = min(i + block_size, len(words))
                    block_result['block_text'] = block_text[:100] + '...' if len(block_text) > 100 else block_text
                    blocks.append(block_result)
            
            return blocks
            
        except Exception as e:
            logger.error(f"Error detecting mixed language blocks: {str(e)}")
            return []
    
    def get_supported_languages(self) -> Dict[str, List[str]]:
        """Get list of supported languages by detection method"""
        supported = {
            'langdetect': [
                'en', 'es', 'fr', 'de', 'it', 'pt', 'nl', 'sv', 'no', 'da', 'fi', 'et', 'lv', 'lt',
                'pl', 'cs', 'sk', 'hu', 'ro', 'hr', 'sl', 'mt', 'sq', 'eu', 'ca', 'gl', 'cy', 'ga',
                'is', 'tr', 'az', 'uz', 'tk', 'ky', 'ar', 'fa', 'ur', 'ps', 'zh', 'ja', 'ko', 'hi',
                'bn', 'gu', 'pa', 'ta', 'te', 'kn', 'ml', 'or', 'as', 'mr', 'ne', 'th', 'el', 'ru',
                'uk', 'bg', 'sr', 'mk', 'be', 'mn', 'kk', 'he', 'yi', 'hy', 'ka'
            ] if self.langdetect_available else [],
            
            'scripts': list(self.script_patterns.keys()),
            
            'heuristic': list(self.language_scripts.keys())
        }
        
        return supported
