import os
import tempfile
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

from .ocr_engine import OCREngine
from .layout_analyzer import LayoutAnalyzer
from .language_detector import LanguageDetector
from .content_classifier import ContentClassifier
from .output_generator import OutputGenerator
from utils.file_handler import FileHandler
from utils.image_processor import ImageProcessor
from utils.text_cleaner import TextCleaner

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Main document processing orchestrator"""
    
    def __init__(self):
        self.ocr_engine = OCREngine()
        self.layout_analyzer = LayoutAnalyzer()
        self.language_detector = LanguageDetector()
        self.content_classifier = ContentClassifier()
        self.output_generator = OutputGenerator()
        self.file_handler = FileHandler()
        self.image_processor = ImageProcessor()
        self.text_cleaner = TextCleaner()
        
        logger.info("DocumentProcessor initialized successfully")
    
    def process_document(self, file_path: str, settings: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a document through the complete pipeline
        
        Args:
            file_path: Path to the document file
            settings: Processing configuration settings
            
        Returns:
            Dictionary containing processing results
        """
        try:
            start_time = datetime.now()
            logger.info(f"Starting to process document: {file_path}")
            
            # Initialize result structure
            result = {
                'file_path': file_path,
                'filename': Path(file_path).name,
                'processing_start': start_time.isoformat(),
                'content_blocks': [],
                'detected_languages': set(),
                'confidence_score': 0.0,
                'metadata': {},
                'errors': [],
                'warnings': []
            }
            
            # Step 1: Convert document to images
            logger.info("Step 1: Converting document to images")
            images = self._convert_to_images(file_path, result)
            if not images:
                raise ValueError("Failed to convert document to images")
            
            # Step 2: Process each page/image
            logger.info(f"Step 2: Processing {len(images)} pages/images")
            all_content_blocks = []
            page_languages = set()
            confidence_scores = []
            
            for page_num, image in enumerate(images):
                page_result = self._process_page(image, page_num, settings)
                all_content_blocks.extend(page_result['content_blocks'])
                page_languages.update(page_result['detected_languages'])
                confidence_scores.append(page_result['confidence_score'])
            
            # Step 3: Merge and organize content
            logger.info("Step 3: Merging and organizing content")
            result['content_blocks'] = self._merge_content_blocks(all_content_blocks)
            result['detected_languages'] = list(page_languages)
            result['confidence_score'] = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
            
            # Step 4: Generate outputs
            logger.info("Step 4: Generating output formats")
            self._generate_outputs(result, settings)
            
            # Step 5: Add metadata
            result['metadata'] = self._generate_metadata(result, settings)
            
            # Calculate processing time
            end_time = datetime.now()
            result['processing_end'] = end_time.isoformat()
            result['processing_duration'] = (end_time - start_time).total_seconds()
            
            # Add summary statistics
            result.update(self._calculate_statistics(result))
            
            logger.info(f"Document processing completed successfully in {result['processing_duration']:.2f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {str(e)}")
            return {
                'file_path': file_path,
                'filename': Path(file_path).name,
                'error': str(e),
                'processing_duration': (datetime.now() - start_time).total_seconds()
            }
    
    def _convert_to_images(self, file_path: str, result: Dict) -> List[Any]:
        """Convert document to images for processing"""
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.pdf':
                images = self.file_handler.pdf_to_images(file_path)
            elif file_ext in ['.docx', '.doc']:
                images = self.file_handler.docx_to_images(file_path)
            elif file_ext in ['.pptx', '.ppt']:
                images = self.file_handler.pptx_to_images(file_path)
            elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                images = [self.file_handler.load_image(file_path)]
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
            
            # Enhance images
            enhanced_images = []
            for img in images:
                enhanced_img = self.image_processor.enhance_image(img)
                enhanced_images.append(enhanced_img)
            
            result['total_pages'] = len(enhanced_images)
            return enhanced_images
            
        except Exception as e:
            logger.error(f"Error converting document to images: {str(e)}")
            result['errors'].append(f"Image conversion error: {str(e)}")
            return []
    
    def _process_page(self, image, page_num: int, settings: Dict) -> Dict:
        """Process a single page/image"""
        try:
            logger.info(f"Processing page {page_num + 1}")
            
            # Step 1: Layout Analysis
            layout_result = self.layout_analyzer.analyze_layout(image)
            
            # Step 2: OCR on detected regions
            content_blocks = []
            detected_languages = set()
            confidence_scores = []
            
            for region in layout_result['regions']:
                # Extract region from image
                region_image = self.image_processor.extract_region(image, region['bbox'])
                
                # Perform OCR
                ocr_result = self.ocr_engine.extract_text(
                    region_image,
                    confidence_threshold=settings.get('ocr_confidence', 0.7),
                    use_gpu=settings.get('use_gpu', False),
                    languages=settings.get('selected_languages')
                )
                
                if ocr_result['text'].strip():
                    # Language detection
                    lang_result = self.language_detector.detect_language(ocr_result['text'])
                    detected_languages.update(lang_result['languages'])
                    
                    # Content classification
                    classification = self.content_classifier.classify_content(
                        ocr_result['text'],
                        region['type'],
                        region_image
                    )
                    
                    # Clean text
                    cleaned_text = self.text_cleaner.clean_text(
                        ocr_result['text'],
                        lang_result['primary_language']
                    )
                    
                    # Create content block
                    content_block = {
                        'id': f"page_{page_num}_block_{len(content_blocks)}",
                        'page_number': page_num,
                        'type': classification['type'],
                        'subtype': classification.get('subtype'),
                        'text': cleaned_text,
                        'original_text': ocr_result['text'],
                        'bbox': region['bbox'],
                        'confidence': ocr_result['confidence'],
                        'languages': lang_result['languages'],
                        'primary_language': lang_result['primary_language'],
                        'reading_order': region.get('reading_order', 0),
                        'metadata': {
                            'font_size': region.get('font_size'),
                            'is_bold': region.get('is_bold', False),
                            'is_italic': region.get('is_italic', False),
                            'text_color': region.get('text_color'),
                            'background_color': region.get('background_color')
                        }
                    }
                    
                    # Add special processing for tables
                    if classification['type'] == 'table':
                        table_data = self._extract_table_data(region_image, ocr_result)
                        content_block['table_data'] = table_data
                    
                    # Add special processing for images/charts
                    elif classification['type'] in ['image', 'chart', 'figure']:
                        image_analysis = self._analyze_image_content(region_image)
                        content_block['image_analysis'] = image_analysis
                    
                    content_blocks.append(content_block)
                    confidence_scores.append(ocr_result['confidence'])
            
            return {
                'page_number': page_num,
                'content_blocks': content_blocks,
                'detected_languages': detected_languages,
                'confidence_score': sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0,
                'layout_info': layout_result
            }
            
        except Exception as e:
            logger.error(f"Error processing page {page_num}: {str(e)}")
            return {
                'page_number': page_num,
                'content_blocks': [],
                'detected_languages': set(),
                'confidence_score': 0.0,
                'error': str(e)
            }
    
    def _merge_content_blocks(self, all_blocks: List[Dict]) -> List[Dict]:
        """Merge and organize content blocks across pages"""
        try:
            # Sort by page number and reading order
            sorted_blocks = sorted(all_blocks, key=lambda x: (x['page_number'], x['reading_order']))
            
            # Merge consecutive text blocks of the same type
            merged_blocks = []
            current_block = None
            
            for block in sorted_blocks:
                if (current_block and 
                    current_block['type'] == block['type'] == 'paragraph' and
                    current_block['primary_language'] == block['primary_language'] and
                    current_block['page_number'] == block['page_number']):
                    
                    # Merge with previous block
                    current_block['text'] += '\n' + block['text']
                    current_block['original_text'] += '\n' + block['original_text']
                    current_block['confidence'] = (current_block['confidence'] + block['confidence']) / 2
                else:
                    if current_block:
                        merged_blocks.append(current_block)
                    current_block = block
            
            if current_block:
                merged_blocks.append(current_block)
            
            return merged_blocks
            
        except Exception as e:
            logger.error(f"Error merging content blocks: {str(e)}")
            return all_blocks
    
    def _extract_table_data(self, image, ocr_result: Dict) -> Dict:
        """Extract structured table data"""
        try:
            # This is a simplified table extraction
            # In a real implementation, you'd use more sophisticated table detection
            lines = ocr_result['text'].split('\n')
            table_data = {
                'rows': [],
                'columns': 0,
                'headers': []
            }
            
            for line in lines:
                if line.strip():
                    # Simple column detection based on whitespace
                    cells = [cell.strip() for cell in line.split('\t') if cell.strip()]
                    if not cells:
                        cells = [cell.strip() for cell in line.split('  ') if cell.strip()]
                    
                    if cells:
                        table_data['rows'].append(cells)
                        table_data['columns'] = max(table_data['columns'], len(cells))
            
            # First row as headers if available
            if table_data['rows']:
                table_data['headers'] = table_data['rows'][0]
            
            return table_data
            
        except Exception as e:
            logger.error(f"Error extracting table data: {str(e)}")
            return {'error': str(e)}
    
    def _analyze_image_content(self, image) -> Dict:
        """Analyze image/chart content"""
        try:
            # This would typically use a vision model for image analysis
            # For now, return basic image properties
            import numpy as np
            
            if hasattr(image, 'shape'):
                height, width = image.shape[:2]
                return {
                    'width': int(width),
                    'height': int(height),
                    'aspect_ratio': round(width / height, 2),
                    'description': 'Image content detected',
                    'alt_text': 'Automatically detected image or chart'
                }
            else:
                return {
                    'description': 'Image content detected',
                    'alt_text': 'Automatically detected image or chart'
                }
                
        except Exception as e:
            logger.error(f"Error analyzing image content: {str(e)}")
            return {'error': str(e)}
    
    def _generate_outputs(self, result: Dict, settings: Dict):
        """Generate different output formats"""
        try:
            # Generate Markdown
            result['markdown_content'] = self.output_generator.generate_markdown(
                result['content_blocks'],
                preserve_formatting=settings.get('preserve_formatting', True)
            )
            
            # Generate JSON
            result['json_output'] = self.output_generator.generate_json(
                result['content_blocks'],
                include_confidence=settings.get('include_confidence', True),
                metadata=result.get('metadata', {})
            )
            
            # Generate HTML
            result['html_content'] = self.output_generator.generate_html(
                result['content_blocks'],
                title=result['filename']
            )
            
            # Generate summary if requested
            if settings.get('generate_summary', False):
                result['ai_summary'] = self.output_generator.generate_summary(
                    result['content_blocks']
                )
            
        except Exception as e:
            logger.error(f"Error generating outputs: {str(e)}")
            result['errors'].append(f"Output generation error: {str(e)}")
    
    def _generate_metadata(self, result: Dict, settings: Dict) -> Dict:
        """Generate comprehensive metadata"""
        return {
            'processing_settings': settings,
            'file_info': {
                'filename': result['filename'],
                'total_pages': result.get('total_pages', 1),
                'file_size': os.path.getsize(result['file_path']) if os.path.exists(result['file_path']) else 0
            },
            'content_analysis': {
                'total_blocks': len(result['content_blocks']),
                'block_types': self._count_block_types(result['content_blocks']),
                'languages_detected': result['detected_languages'],
                'average_confidence': result['confidence_score']
            },
            'processing_info': {
                'processing_duration': result.get('processing_duration', 0),
                'timestamp': result.get('processing_start'),
                'version': '1.0.0'
            }
        }
    
    def _count_block_types(self, blocks: List[Dict]) -> Dict[str, int]:
        """Count different types of content blocks"""
        counts = {}
        for block in blocks:
            block_type = block.get('type', 'unknown')
            counts[block_type] = counts.get(block_type, 0) + 1
        return counts
    
    def _calculate_statistics(self, result: Dict) -> Dict:
        """Calculate summary statistics"""
        blocks = result.get('content_blocks', [])
        
        total_text = ' '.join([block.get('text', '') for block in blocks])
        
        return {
            'total_text_length': len(total_text),
            'total_words': len(total_text.split()),
            'images_processed': len([b for b in blocks if b.get('type') in ['image', 'chart', 'figure']]),
            'tables_extracted': len([b for b in blocks if b.get('type') == 'table']),
            'paragraphs_found': len([b for b in blocks if b.get('type') == 'paragraph']),
            'headings_found': len([b for b in blocks if b.get('type') in ['heading', 'subheading']])
        }
