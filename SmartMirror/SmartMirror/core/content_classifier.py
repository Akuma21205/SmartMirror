import logging
from typing import Dict, List, Any, Optional
import re
import numpy as np
from collections import Counter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ContentClassifier:
    """Intelligent content classification for document elements"""
    
    def __init__(self):
        self.initialized = False
        self._initialize_classifiers()
    
    def _initialize_classifiers(self):
        """Initialize classification models and patterns"""
        try:
            # Initialize text patterns for different content types
            self._initialize_text_patterns()
            
            # Initialize image analysis patterns
            self._initialize_image_patterns()
            
            # Initialize table detection patterns
            self._initialize_table_patterns()
            
            self.initialized = True
            logger.info("Content classifier initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing content classifier: {str(e)}")
            self.initialized = False
    
    def _initialize_text_patterns(self):
        """Initialize text-based classification patterns"""
        # Heading patterns
        self.heading_patterns = [
            re.compile(r'^[A-Z][^.!?]*$'),  # All caps or title case without sentence ending
            re.compile(r'^\d+\.?\s+[A-Z]'),  # Numbered headings
            re.compile(r'^[IVX]+\.?\s+[A-Z]'),  # Roman numeral headings
            re.compile(r'^(Chapter|Section|Part|Article)\s+\d+', re.IGNORECASE),
            re.compile(r'^[A-Z\s]{5,}$'),  # All caps text (likely headings)
        ]
        
        # List patterns
        self.list_patterns = [
            re.compile(r'^\s*[•·‣⁃]\s+'),  # Bullet points
            re.compile(r'^\s*[\-\*\+]\s+'),  # Dash/asterisk bullets
            re.compile(r'^\s*\d+[\.\)]\s+'),  # Numbered lists
            re.compile(r'^\s*[a-zA-Z][\.\)]\s+'),  # Lettered lists
            re.compile(r'^\s*[ivx]+[\.\)]\s+'),  # Roman numeral lists
        ]
        
        # Table patterns
        self.table_indicators = [
            re.compile(r'\t'),  # Tab-separated values
            re.compile(r'\s{3,}'),  # Multiple spaces (column separators)
            re.compile(r'\|'),  # Pipe separators
            re.compile(r'^[\w\s]+\s+[\d\$%]+', re.MULTILINE),  # Text followed by numbers
        ]
        
        # Form field patterns
        self.form_patterns = [
            re.compile(r'___+'),  # Blank lines for filling
            re.compile(r'\[\s*\]'),  # Checkboxes
            re.compile(r'Name\s*:?\s*_+', re.IGNORECASE),
            re.compile(r'Date\s*:?\s*_+', re.IGNORECASE),
            re.compile(r'Signature\s*:?\s*_+', re.IGNORECASE),
        ]
        
        # Citation/reference patterns
        self.citation_patterns = [
            re.compile(r'\[\d+\]'),  # [1], [2], etc.
            re.compile(r'\(\w+\s+\d{4}\)'),  # (Author 2020)
            re.compile(r'et\s+al\.', re.IGNORECASE),
            re.compile(r'doi\s*:', re.IGNORECASE),
            re.compile(r'https?://\S+'),  # URLs
        ]
        
        # Caption patterns
        self.caption_patterns = [
            re.compile(r'^(Figure|Fig|Table|Chart|Diagram)\s+\d+', re.IGNORECASE),
            re.compile(r'^(Image|Photo|Picture)\s+\d+', re.IGNORECASE),
            re.compile(r'^\w+\s+\d+:\s+', re.IGNORECASE),  # "Table 1: Description"
        ]
    
    def _initialize_image_patterns(self):
        """Initialize patterns for image classification"""
        # These would be used with actual image analysis
        self.chart_indicators = [
            'bar', 'chart', 'graph', 'plot', 'diagram', 'histogram',
            'pie', 'line', 'scatter', 'axis', 'legend', 'data'
        ]
        
        self.figure_indicators = [
            'photograph', 'image', 'picture', 'photo', 'illustration',
            'drawing', 'sketch', 'artwork', 'logo', 'icon'
        ]
    
    def _initialize_table_patterns(self):
        """Initialize table structure detection patterns"""
        self.table_structure_patterns = {
            'header_indicators': [
                'name', 'id', 'date', 'type', 'status', 'amount',
                'description', 'category', 'value', 'total'
            ],
            'numeric_column_threshold': 0.7,  # 70% of cells should be numeric
            'min_columns': 2,
            'min_rows': 2
        }
    
    def classify_content(self, text: str, region_type: str = None, 
                        image: Any = None) -> Dict[str, Any]:
        """
        Classify content type based on text, region type, and image analysis
        
        Args:
            text: Extracted text content
            region_type: Layout-detected region type (if available)
            image: Image region (for visual analysis)
            
        Returns:
            Dictionary containing classification results
        """
        try:
            if not text and not image:
                return {
                    'type': 'unknown',
                    'confidence': 0.0,
                    'features': []
                }
            
            # Text-based classification
            text_classification = self._classify_text_content(text) if text else {}
            
            # Image-based classification
            image_classification = self._classify_image_content(image) if image is not None else {}
            
            # Combine classifications
            final_classification = self._combine_classifications(
                text_classification, 
                image_classification, 
                region_type
            )
            
            # Add detailed features
            final_classification['features'] = self._extract_content_features(text, image)
            
            return final_classification
            
        except Exception as e:
            logger.error(f"Error in content classification: {str(e)}")
            return {
                'type': 'unknown',
                'confidence': 0.0,
                'features': [],
                'error': str(e)
            }
    
    def _classify_text_content(self, text: str) -> Dict[str, Any]:
        """Classify content based on text analysis"""
        try:
            if not text or not text.strip():
                return {'type': 'empty', 'confidence': 1.0}
            
            cleaned_text = text.strip()
            lines = cleaned_text.split('\n')
            
            # Check for different content types
            classifications = []
            
            # Check for headings
            heading_score = self._calculate_heading_score(cleaned_text, lines)
            if heading_score > 0.3:
                classifications.append(('heading', heading_score))
            
            # Check for lists
            list_score = self._calculate_list_score(lines)
            if list_score > 0.3:
                classifications.append(('list', list_score))
            
            # Check for tables
            table_score = self._calculate_table_score(cleaned_text, lines)
            if table_score > 0.3:
                classifications.append(('table', table_score))
            
            # Check for forms
            form_score = self._calculate_form_score(cleaned_text)
            if form_score > 0.3:
                classifications.append(('form', form_score))
            
            # Check for citations/references
            citation_score = self._calculate_citation_score(cleaned_text)
            if citation_score > 0.5:
                classifications.append(('citation', citation_score))
            
            # Check for captions
            caption_score = self._calculate_caption_score(cleaned_text)
            if caption_score > 0.5:
                classifications.append(('caption', caption_score))
            
            # Default to paragraph if no specific type detected
            if not classifications:
                paragraph_score = self._calculate_paragraph_score(cleaned_text, lines)
                classifications.append(('paragraph', paragraph_score))
            
            # Sort by confidence and return best match
            classifications.sort(key=lambda x: x[1], reverse=True)
            best_type, confidence = classifications[0]
            
            return {
                'type': best_type,
                'confidence': confidence,
                'all_scores': dict(classifications),
                'method': 'text_analysis'
            }
            
        except Exception as e:
            logger.error(f"Error in text classification: {str(e)}")
            return {'type': 'paragraph', 'confidence': 0.5}
    
    def _calculate_heading_score(self, text: str, lines: List[str]) -> float:
        """Calculate likelihood of text being a heading"""
        try:
            score = 0.0
            
            # Single line bias
            if len(lines) == 1:
                score += 0.3
            
            # Length bias (headings are usually shorter)
            if len(text) < 100:
                score += 0.2
            elif len(text) > 300:
                score -= 0.3
            
            # Pattern matching
            for pattern in self.heading_patterns:
                if pattern.search(text):
                    score += 0.4
                    break
            
            # All caps check
            if text.isupper() and len(text) > 3:
                score += 0.3
            
            # Title case check
            words = text.split()
            if len(words) > 1 and sum(1 for w in words if w[0].isupper()) / len(words) > 0.7:
                score += 0.2
            
            # No sentence endings
            if not any(text.strip().endswith(p) for p in '.!?'):
                score += 0.1
            
            return min(1.0, score)
            
        except Exception:
            return 0.0
    
    def _calculate_list_score(self, lines: List[str]) -> float:
        """Calculate likelihood of text being a list"""
        try:
            if len(lines) < 2:
                return 0.0
            
            list_items = 0
            for line in lines:
                if any(pattern.match(line) for pattern in self.list_patterns):
                    list_items += 1
            
            # Score based on percentage of lines that look like list items
            score = list_items / len(lines)
            
            # Bonus if most lines are list items
            if score > 0.8:
                score += 0.2
            
            return min(1.0, score)
            
        except Exception:
            return 0.0
    
    def _calculate_table_score(self, text: str, lines: List[str]) -> float:
        """Calculate likelihood of text being a table"""
        try:
            score = 0.0
            
            # Check for table indicators
            for pattern in self.table_indicators:
                if pattern.search(text):
                    score += 0.3
            
            # Check for consistent column structure
            if len(lines) >= 2:
                # Analyze column consistency
                column_counts = []
                for line in lines:
                    if line.strip():
                        # Count potential columns (by tabs, multiple spaces, or pipes)
                        cols = max(
                            len(line.split('\t')),
                            len(re.split(r'\s{2,}', line)),
                            len(line.split('|'))
                        )
                        column_counts.append(cols)
                
                if column_counts:
                    # Check consistency
                    most_common_cols = Counter(column_counts).most_common(1)[0][0]
                    consistency = column_counts.count(most_common_cols) / len(column_counts)
                    
                    if consistency > 0.7 and most_common_cols > 1:
                        score += 0.4
            
            # Check for numeric data (common in tables)
            numeric_pattern = re.compile(r'\d+[\d\.,]*')
            numeric_matches = len(numeric_pattern.findall(text))
            word_count = len(text.split())
            
            if word_count > 0 and numeric_matches / word_count > 0.3:
                score += 0.2
            
            return min(1.0, score)
            
        except Exception:
            return 0.0
    
    def _calculate_form_score(self, text: str) -> float:
        """Calculate likelihood of text being a form"""
        try:
            score = 0.0
            
            for pattern in self.form_patterns:
                matches = len(pattern.findall(text))
                if matches > 0:
                    score += min(0.3, matches * 0.1)
            
            # Check for field-like structure
            if ':' in text:
                colon_lines = [line for line in text.split('\n') if ':' in line]
                score += min(0.3, len(colon_lines) * 0.05)
            
            return min(1.0, score)
            
        except Exception:
            return 0.0
    
    def _calculate_citation_score(self, text: str) -> float:
        """Calculate likelihood of text being citations/references"""
        try:
            score = 0.0
            
            for pattern in self.citation_patterns:
                matches = len(pattern.findall(text))
                if matches > 0:
                    score += min(0.4, matches * 0.1)
            
            # Check for common reference words
            ref_words = ['reference', 'bibliography', 'citation', 'source']
            for word in ref_words:
                if word in text.lower():
                    score += 0.2
                    break
            
            return min(1.0, score)
            
        except Exception:
            return 0.0
    
    def _calculate_caption_score(self, text: str) -> float:
        """Calculate likelihood of text being a caption"""
        try:
            score = 0.0
            
            for pattern in self.caption_patterns:
                if pattern.match(text):
                    score += 0.6
                    break
            
            # Short descriptive text
            if 10 < len(text) < 200:
                score += 0.2
            
            # Single line bias for captions
            if '\n' not in text.strip():
                score += 0.1
            
            return min(1.0, score)
            
        except Exception:
            return 0.0
    
    def _calculate_paragraph_score(self, text: str, lines: List[str]) -> float:
        """Calculate likelihood of text being a paragraph"""
        try:
            score = 0.5  # Base score for paragraph
            
            # Multiple sentences
            sentences = re.split(r'[.!?]+', text)
            if len(sentences) > 2:
                score += 0.2
            
            # Reasonable length
            if 50 < len(text) < 1000:
                score += 0.2
            
            # Contains common words and proper sentence structure
            if re.search(r'\b(the|and|or|but|in|on|at|to|for|of|with|by)\b', text.lower()):
                score += 0.1
            
            return min(1.0, score)
            
        except Exception:
            return 0.5
    
    def _classify_image_content(self, image: Any) -> Dict[str, Any]:
        """Classify content based on image analysis"""
        try:
            if image is None:
                return {}
            
            # Basic image analysis (in a real implementation, you'd use computer vision models)
            classification = self._analyze_image_basic(image)
            
            return {
                'type': classification.get('type', 'figure'),
                'confidence': classification.get('confidence', 0.5),
                'method': 'image_analysis',
                'properties': classification.get('properties', {})
            }
            
        except Exception as e:
            logger.error(f"Error in image classification: {str(e)}")
            return {}
    
    def _analyze_image_basic(self, image: Any) -> Dict[str, Any]:
        """Basic image analysis"""
        try:
            import cv2
            
            if hasattr(image, 'shape'):
                height, width = image.shape[:2]
                aspect_ratio = width / height if height > 0 else 1
                
                # Simple heuristics for image classification
                if aspect_ratio > 3:
                    # Very wide images might be charts/graphs
                    return {
                        'type': 'chart',
                        'confidence': 0.6,
                        'properties': {'aspect_ratio': aspect_ratio, 'width': width, 'height': height}
                    }
                elif 0.8 < aspect_ratio < 1.2:
                    # Square-ish images might be photos or diagrams
                    return {
                        'type': 'figure',
                        'confidence': 0.5,
                        'properties': {'aspect_ratio': aspect_ratio, 'width': width, 'height': height}
                    }
                else:
                    return {
                        'type': 'image',
                        'confidence': 0.5,
                        'properties': {'aspect_ratio': aspect_ratio, 'width': width, 'height': height}
                    }
            
            return {'type': 'figure', 'confidence': 0.3}
            
        except Exception:
            return {'type': 'figure', 'confidence': 0.3}
    
    def _combine_classifications(self, text_class: Dict, image_class: Dict, 
                               region_type: Optional[str]) -> Dict[str, Any]:
        """Combine different classification results"""
        try:
            # Priority order: region_type > text_class > image_class
            
            final_type = 'unknown'
            final_confidence = 0.0
            classification_sources = []
            
            # Use region type if available and reliable
            if region_type and region_type != 'unknown':
                final_type = region_type
                final_confidence = 0.7  # Medium confidence for layout-detected type
                classification_sources.append('layout_analysis')
            
            # Override or supplement with text classification
            if text_class and text_class.get('confidence', 0) > 0.5:
                if text_class['confidence'] > final_confidence:
                    final_type = text_class['type']
                    final_confidence = text_class['confidence']
                classification_sources.append('text_analysis')
            
            # Use image classification if nothing else is confident
            if (image_class and 
                image_class.get('confidence', 0) > final_confidence and 
                final_confidence < 0.6):
                final_type = image_class['type']
                final_confidence = image_class['confidence']
                classification_sources.append('image_analysis')
            
            # Default fallback
            if final_type == 'unknown':
                final_type = 'paragraph'
                final_confidence = 0.3
                classification_sources.append('default')
            
            return {
                'type': final_type,
                'confidence': final_confidence,
                'sources': classification_sources,
                'text_classification': text_class,
                'image_classification': image_class,
                'region_type': region_type
            }
            
        except Exception as e:
            logger.error(f"Error combining classifications: {str(e)}")
            return {
                'type': 'paragraph',
                'confidence': 0.3,
                'error': str(e)
            }
    
    def _extract_content_features(self, text: str, image: Any) -> List[str]:
        """Extract detailed features for the content"""
        try:
            features = []
            
            if text:
                # Text features
                if len(text) < 50:
                    features.append('short_text')
                elif len(text) > 500:
                    features.append('long_text')
                
                if text.isupper():
                    features.append('all_caps')
                
                if re.search(r'\d', text):
                    features.append('contains_numbers')
                
                if re.search(r'[.!?]{2,}', text):
                    features.append('multiple_punctuation')
                
                if re.search(r'https?://', text):
                    features.append('contains_urls')
                
                # Language-specific features
                if re.search(r'[^\x00-\x7F]', text):
                    features.append('non_ascii_characters')
            
            if image is not None:
                # Image features
                features.append('has_image_content')
                
                if hasattr(image, 'shape'):
                    height, width = image.shape[:2]
                    if width > height * 2:
                        features.append('wide_image')
                    elif height > width * 2:
                        features.append('tall_image')
                    else:
                        features.append('balanced_aspect_ratio')
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting content features: {str(e)}")
            return []
    
    def classify_table_structure(self, text: str) -> Dict[str, Any]:
        """Detailed table structure analysis"""
        try:
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            if len(lines) < 2:
                return {'is_table': False, 'confidence': 0.0}
            
            # Analyze table structure
            structure_analysis = {
                'rows': len(lines),
                'estimated_columns': 0,
                'has_headers': False,
                'column_types': [],
                'separator_type': 'space'
            }
            
            # Detect separator type and column count
            separator_scores = {
                'tab': sum(1 for line in lines if '\t' in line) / len(lines),
                'pipe': sum(1 for line in lines if '|' in line) / len(lines),
                'space': sum(1 for line in lines if re.search(r'\s{2,}', line)) / len(lines)
            }
            
            best_separator = max(separator_scores.items(), key=lambda x: x[1])
            structure_analysis['separator_type'] = best_separator[0]
            
            # Estimate columns based on best separator
            if best_separator[0] == 'tab':
                cols = [len(line.split('\t')) for line in lines]
            elif best_separator[0] == 'pipe':
                cols = [len(line.split('|')) for line in lines]
            else:
                cols = [len(re.split(r'\s{2,}', line)) for line in lines]
            
            structure_analysis['estimated_columns'] = max(cols) if cols else 0
            
            # Check for headers (first row different from others)
            if len(lines) > 1:
                first_row_pattern = self._analyze_row_pattern(lines[0])
                other_rows_pattern = self._analyze_row_pattern(' '.join(lines[1:]))
                
                if (first_row_pattern.get('has_text', False) and 
                    other_rows_pattern.get('numeric_ratio', 0) > 0.3):
                    structure_analysis['has_headers'] = True
            
            # Confidence calculation
            confidence = min(1.0, best_separator[1] + 
                           (0.3 if structure_analysis['estimated_columns'] > 1 else 0) +
                           (0.2 if structure_analysis['has_headers'] else 0))
            
            return {
                'is_table': confidence > 0.5,
                'confidence': confidence,
                'structure': structure_analysis
            }
            
        except Exception as e:
            logger.error(f"Error in table structure analysis: {str(e)}")
            return {'is_table': False, 'confidence': 0.0, 'error': str(e)}
    
    def _analyze_row_pattern(self, row: str) -> Dict[str, Any]:
        """Analyze pattern in a table row"""
        try:
            words = row.split()
            if not words:
                return {}
            
            numeric_words = sum(1 for word in words if re.match(r'^\d+[\d\.,]*$', word))
            text_words = len(words) - numeric_words
            
            return {
                'total_words': len(words),
                'numeric_words': numeric_words,
                'text_words': text_words,
                'numeric_ratio': numeric_words / len(words) if words else 0,
                'has_text': text_words > 0,
                'has_numbers': numeric_words > 0
            }
            
        except Exception:
            return {}
