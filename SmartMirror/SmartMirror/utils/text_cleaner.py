import logging
from typing import Dict, List, Any, Optional, Tuple
import re
import unicodedata
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextCleaner:
    """Advanced text cleaning and normalization utilities"""
    
    def __init__(self):
        self.initialized = False
        self._initialize_cleaning_rules()
    
    def _initialize_cleaning_rules(self):
        """Initialize text cleaning rules and patterns"""
        try:
            # Common OCR errors and corrections
            self.ocr_corrections = {
                # Common character misrecognitions
                'rn': 'm',  # Sometimes 'rn' is read as 'm'
                'cl': 'd',  # 'cl' misread as 'd'
                '0': 'O',   # Zero vs letter O (context dependent)
                '1': 'l',   # One vs letter l (context dependent)
                '5': 'S',   # Five vs letter S (context dependent)
                
                # Common word corrections
                'teh': 'the',
                'adn': 'and',
                'hte': 'the',
                'taht': 'that',
                'ths': 'this',
                'wth': 'with',
                'fo': 'of',
                'ot': 'to',
                'forma': 'format',
                'infomation': 'information',
                'recieve': 'receive',
                'seperate': 'separate',
                'definately': 'definitely',
            }
            
            # Regex patterns for different types of noise
            self.noise_patterns = {
                # Extra whitespace
                'excess_whitespace': re.compile(r'\s{2,}'),
                'line_breaks': re.compile(r'\n{3,}'),
                'mixed_spaces': re.compile(r'[ \t]+'),
                
                # OCR artifacts
                'scattered_dots': re.compile(r'\.{3,}'),
                'scattered_dashes': re.compile(r'-{3,}'),
                'random_chars': re.compile(r'[^\w\s\.,;:!?\-\'"()[\]{}]'),
                'isolated_chars': re.compile(r'\b[a-zA-Z]\b(?!\.|,)'),
                
                # Formatting artifacts
                'page_numbers': re.compile(r'^\s*\d+\s*$', re.MULTILINE),
                'headers_footers': re.compile(r'^[A-Z\s]{10,}$', re.MULTILINE),
                'bullet_artifacts': re.compile(r'^[•·‣⁃\-\*\+]\s*$', re.MULTILINE),
                
                # URL and email artifacts
                'broken_urls': re.compile(r'https?://\S*|\S*\.com\S*|\S*\.org\S*'),
                'email_artifacts': re.compile(r'\S*@\S*\.\S*'),
            }
            
            # Language-specific cleaning rules
            self.language_rules = {
                'en': {
                    'contractions': {
                        "won't": "will not",
                        "can't": "cannot",
                        "n't": " not",
                        "'re": " are",
                        "'ve": " have",
                        "'ll": " will",
                        "'d": " would",
                        "'m": " am"
                    }
                },
                'es': {
                    'accents': True,  # Preserve Spanish accents
                    'special_chars': ['ñ', 'Ñ', '¿', '¡']
                },
                'fr': {
                    'accents': True,  # Preserve French accents
                    'special_chars': ['ç', 'Ç', 'œ', 'Œ']
                },
                'de': {
                    'special_chars': ['ä', 'ö', 'ü', 'Ä', 'Ö', 'Ü', 'ß']
                }
            }
            
            # Unicode categories to preserve or remove
            self.unicode_categories = {
                'preserve': ['Lu', 'Ll', 'Lt', 'Lm', 'Lo', 'Nd', 'Pc', 'Pd', 'Pe', 'Pf', 'Pi', 'Po', 'Ps', 'Zs'],
                'remove': ['Cc', 'Cf', 'Cn', 'Co', 'Cs']
            }
            
            self.initialized = True
            logger.info("Text cleaner initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing text cleaner: {str(e)}")
            self.initialized = False
    
    def clean_text(self, text: str, language: str = 'en', 
                   cleaning_level: str = 'medium') -> str:
        """
        Clean and normalize text with language-aware processing
        
        Args:
            text: Input text to clean
            language: Primary language of the text
            cleaning_level: 'light', 'medium', or 'aggressive'
            
        Returns:
            Cleaned text string
        """
        try:
            if not text or not text.strip():
                return ""
            
            cleaned_text = text
            
            # Apply cleaning based on level
            if cleaning_level == 'light':
                cleaned_text = self._light_cleaning(cleaned_text, language)
            elif cleaning_level == 'aggressive':
                cleaned_text = self._aggressive_cleaning(cleaned_text, language)
            else:  # medium
                cleaned_text = self._medium_cleaning(cleaned_text, language)
            
            # Final normalization
            cleaned_text = self._final_normalization(cleaned_text, language)
            
            logger.debug(f"Cleaned text with {cleaning_level} level for language {language}")
            return cleaned_text.strip()
            
        except Exception as e:
            logger.error(f"Error cleaning text: {str(e)}")
            return text  # Return original text if cleaning fails
    
    def _light_cleaning(self, text: str, language: str) -> str:
        """Light cleaning - minimal changes"""
        try:
            # Basic whitespace normalization
            text = self.noise_patterns['excess_whitespace'].sub(' ', text)
            text = self.noise_patterns['mixed_spaces'].sub(' ', text)
            
            # Remove obvious artifacts
            text = self.noise_patterns['scattered_dots'].sub('...', text)
            text = self.noise_patterns['scattered_dashes'].sub('---', text)
            
            # Basic Unicode normalization
            text = unicodedata.normalize('NFKC', text)
            
            return text
            
        except Exception as e:
            logger.error(f"Error in light cleaning: {str(e)}")
            return text
    
    def _medium_cleaning(self, text: str, language: str) -> str:
        """Medium cleaning - balanced approach"""
        try:
            # Start with light cleaning
            text = self._light_cleaning(text, language)
            
            # Remove isolated single characters (likely OCR errors)
            text = self.noise_patterns['isolated_chars'].sub('', text)
            
            # Clean up line breaks
            text = self.noise_patterns['line_breaks'].sub('\n\n', text)
            
            # Remove obvious page artifacts
            text = self.noise_patterns['page_numbers'].sub('', text)
            
            # Language-specific cleaning
            text = self._apply_language_rules(text, language)
            
            # OCR error corrections
            text = self._apply_ocr_corrections(text)
            
            return text
            
        except Exception as e:
            logger.error(f"Error in medium cleaning: {str(e)}")
            return text
    
    def _aggressive_cleaning(self, text: str, language: str) -> str:
        """Aggressive cleaning - removes more potential noise"""
        try:
            # Start with medium cleaning
            text = self._medium_cleaning(text, language)
            
            # Remove random characters (be careful with international text)
            if language in ['en']:  # Only for languages that use basic Latin
                text = self.noise_patterns['random_chars'].sub('', text)
            
            # Remove potential headers/footers
            text = self.noise_patterns['headers_footers'].sub('', text)
            
            # Clean bullet artifacts
            text = self.noise_patterns['bullet_artifacts'].sub('', text)
            
            # More aggressive whitespace cleaning
            text = re.sub(r'\n\s*\n', '\n\n', text)  # Normalize paragraph breaks
            text = re.sub(r'\s+', ' ', text)  # All whitespace to single space
            
            return text
            
        except Exception as e:
            logger.error(f"Error in aggressive cleaning: {str(e)}")
            return text
    
    def _apply_language_rules(self, text: str, language: str) -> str:
        """Apply language-specific cleaning rules"""
        try:
            if language not in self.language_rules:
                return text
            
            rules = self.language_rules[language]
            
            # Handle contractions for English
            if 'contractions' in rules:
                for contraction, expansion in rules['contractions'].items():
                    text = re.sub(r'\b' + re.escape(contraction) + r'\b', expansion, text, flags=re.IGNORECASE)
            
            # Preserve special characters for specific languages
            if 'special_chars' in rules:
                # This ensures special characters are not accidentally removed
                pass  # Implementation would depend on specific requirements
            
            return text
            
        except Exception as e:
            logger.error(f"Error applying language rules: {str(e)}")
            return text
    
    def _apply_ocr_corrections(self, text: str) -> str:
        """Apply common OCR error corrections"""
        try:
            # Word-level corrections
            words = text.split()
            corrected_words = []
            
            for word in words:
                # Check for exact matches first
                lower_word = word.lower()
                if lower_word in self.ocr_corrections:
                    corrected_words.append(self.ocr_corrections[lower_word])
                else:
                    # Apply character-level corrections with context
                    corrected_word = self._correct_word_characters(word)
                    corrected_words.append(corrected_word)
            
            return ' '.join(corrected_words)
            
        except Exception as e:
            logger.error(f"Error applying OCR corrections: {str(e)}")
            return text
    
    def _correct_word_characters(self, word: str) -> str:
        """Apply character-level OCR corrections with context"""
        try:
            corrected = word
            
            # Context-aware corrections
            # Only apply if the correction makes sense in context
            
            # rn -> m (but not in words like "turn", "born")
            if 'rn' in corrected and not re.search(r'[aeiou]rn', corrected):
                corrected = corrected.replace('rn', 'm')
            
            # 0 -> O in likely text contexts
            if re.search(r'[a-zA-Z]0[a-zA-Z]', corrected):
                corrected = re.sub(r'(?<=[a-zA-Z])0(?=[a-zA-Z])', 'O', corrected)
            
            # 1 -> l in likely text contexts
            if re.search(r'[a-zA-Z]1[a-zA-Z]', corrected):
                corrected = re.sub(r'(?<=[a-zA-Z])1(?=[a-zA-Z])', 'l', corrected)
            
            return corrected
            
        except Exception:
            return word
    
    def _final_normalization(self, text: str, language: str) -> str:
        """Apply final normalization steps"""
        try:
            # Unicode normalization
            text = unicodedata.normalize('NFKC', text)
            
            # Fix spacing around punctuation
            text = re.sub(r'\s+([,.;:!?])', r'\1', text)  # Remove space before punctuation
            text = re.sub(r'([,.;:!?])(?=[^\s])', r'\1 ', text)  # Add space after punctuation
            
            # Fix quote spacing
            text = re.sub(r'\s+(["\'])', r'\1', text)  # Remove space before opening quotes
            text = re.sub(r'(["\'])\s+', r'\1 ', text)  # Normalize space after quotes
            
            # Fix parentheses spacing
            text = re.sub(r'\s+([)])', r'\1', text)  # Remove space before closing parenthesis
            text = re.sub(r'([(])\s+', r'\1', text)  # Remove space after opening parenthesis
            
            # Normalize dashes
            text = re.sub(r'\s*[-–—]\s*', ' - ', text)  # Normalize dash spacing
            
            # Final whitespace cleanup
            text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)  # Max 2 consecutive newlines
            text = re.sub(r'[ \t]+', ' ', text)  # Normalize spaces and tabs
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error in final normalization: {str(e)}")
            return text
    
    def detect_and_fix_encoding_issues(self, text: str) -> str:
        """Detect and fix common encoding issues"""
        try:
            # Common encoding issue mappings
            encoding_fixes = {
                'â€™': "'",  # Right single quotation mark
                'â€œ': '"',  # Left double quotation mark
                'â€': '"',   # Right double quotation mark
                'â€"': '–',  # En dash
                'â€"': '—',  # Em dash
                'Â': '',     # Non-breaking space artifact
                'Ã¡': 'á',   # Latin small letter a with acute
                'Ã©': 'é',   # Latin small letter e with acute
                'Ã­': 'í',   # Latin small letter i with acute
                'Ã³': 'ó',   # Latin small letter o with acute
                'Ãº': 'ú',   # Latin small letter u with acute
                'Ã±': 'ñ',   # Latin small letter n with tilde
            }
            
            for wrong, correct in encoding_fixes.items():
                text = text.replace(wrong, correct)
            
            return text
            
        except Exception as e:
            logger.error(f"Error fixing encoding issues: {str(e)}")
            return text
    
    def remove_redundant_content(self, text: str) -> str:
        """Remove redundant or repeated content"""
        try:
            lines = text.split('\n')
            
            # Remove duplicate consecutive lines
            cleaned_lines = []
            prev_line = None
            
            for line in lines:
                line = line.strip()
                if line != prev_line or not line:
                    cleaned_lines.append(line)
                prev_line = line
            
            # Remove lines that are mostly repeated characters
            final_lines = []
            for line in cleaned_lines:
                if not self._is_repetitive_line(line):
                    final_lines.append(line)
            
            return '\n'.join(final_lines)
            
        except Exception as e:
            logger.error(f"Error removing redundant content: {str(e)}")
            return text
    
    def _is_repetitive_line(self, line: str, threshold: float = 0.7) -> bool:
        """Check if a line is mostly repetitive characters"""
        try:
            if len(line) < 10:
                return False
            
            char_counts = Counter(line)
            most_common_char, most_common_count = char_counts.most_common(1)[0]
            
            # If one character makes up more than threshold of the line, it's repetitive
            if most_common_count / len(line) > threshold:
                return True
            
            return False
            
        except Exception:
            return False
    
    def normalize_quotes_and_dashes(self, text: str) -> str:
        """Normalize various quote and dash characters to standard forms"""
        try:
            # Quote normalization
            text = re.sub(r'[\u201C\u201D\u201E]', '"', text)  # Various double quotes to standard
            text = re.sub(r'[\u2018\u2019\u201B]', "'", text)  # Various single quotes to standard
            
            # Dash normalization
            text = re.sub(r'[\u2013\u2014]', '-', text)  # En dash and em dash to hyphen
            
            return text
            
        except Exception as e:
            logger.error(f"Error normalizing quotes and dashes: {str(e)}")
            return text
    
    def fix_word_splitting(self, text: str) -> str:
        """Fix words that were incorrectly split during OCR"""
        try:
            # Common patterns where words get split
            
            # Fix hyphenated words at line breaks
            text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)
            
            # Fix words split by spaces (simple heuristic)
            words = text.split()
            fixed_words = []
            i = 0
            
            while i < len(words):
                current_word = words[i]
                
                # Look for single letters that might be parts of words
                if (i < len(words) - 1 and 
                    len(current_word) == 1 and 
                    current_word.isalpha() and
                    len(words[i + 1]) > 1 and
                    words[i + 1].isalpha()):
                    
                    # Try joining them
                    joined = current_word + words[i + 1]
                    # Simple check: if it looks like a real word (has vowels), join it
                    if re.search(r'[aeiouAEIOU]', joined):
                        fixed_words.append(joined)
                        i += 2  # Skip the next word since we joined it
                        continue
                
                fixed_words.append(current_word)
                i += 1
            
            return ' '.join(fixed_words)
            
        except Exception as e:
            logger.error(f"Error fixing word splitting: {str(e)}")
            return text
    
    def clean_table_text(self, text: str) -> str:
        """Special cleaning for table text content"""
        try:
            # Preserve table structure while cleaning content
            lines = text.split('\n')
            cleaned_lines = []
            
            for line in lines:
                # Clean individual cells but preserve separators
                if '\t' in line:
                    cells = line.split('\t')
                    cleaned_cells = [self.clean_text(cell.strip(), cleaning_level='light') for cell in cells]
                    cleaned_lines.append('\t'.join(cleaned_cells))
                elif '|' in line:
                    cells = line.split('|')
                    cleaned_cells = [self.clean_text(cell.strip(), cleaning_level='light') for cell in cells]
                    cleaned_lines.append('|'.join(cleaned_cells))
                else:
                    # Regular line cleaning
                    cleaned_lines.append(self.clean_text(line, cleaning_level='light'))
            
            return '\n'.join(cleaned_lines)
            
        except Exception as e:
            logger.error(f"Error cleaning table text: {str(e)}")
            return text
    
    def get_text_statistics(self, original_text: str, cleaned_text: str) -> Dict[str, Any]:
        """Get statistics about the cleaning process"""
        try:
            stats = {
                'original_length': len(original_text),
                'cleaned_length': len(cleaned_text),
                'reduction_ratio': 1 - (len(cleaned_text) / len(original_text)) if original_text else 0,
                'original_words': len(original_text.split()),
                'cleaned_words': len(cleaned_text.split()),
                'word_reduction': len(original_text.split()) - len(cleaned_text.split()),
                'original_lines': len(original_text.split('\n')),
                'cleaned_lines': len(cleaned_text.split('\n')),
                'line_reduction': len(original_text.split('\n')) - len(cleaned_text.split('\n'))
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating text statistics: {str(e)}")
            return {'error': str(e)}
