"""
Advanced analytics and insights for document processing
"""
import logging
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter, defaultdict
import re
import json
from datetime import datetime
import base64
from io import BytesIO

logger = logging.getLogger(__name__)

class AdvancedAnalytics:
    """Advanced analytics engine for document processing insights"""
    
    def __init__(self):
        self.metrics_cache = {}
        
    def generate_comprehensive_report(self, content_blocks: List[Dict[str, Any]], 
                                    processing_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive analytics report"""
        try:
            # Analyze document structure
            structure_analysis = self._analyze_document_structure(content_blocks)
            
            # Analyze content quality
            quality_metrics = self._analyze_content_quality(content_blocks)
            
            # Analyze layout complexity
            layout_analysis = self._analyze_layout_complexity(content_blocks)
            
            # Generate accessibility insights
            accessibility_analysis = self._analyze_accessibility(content_blocks)
            
            # Create content visualization data
            visualization_data = self._create_visualization_data(content_blocks)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                structure_analysis, quality_metrics, layout_analysis, accessibility_analysis
            )
            
            return {
                'document_structure': structure_analysis,
                'content_quality': quality_metrics,
                'layout_analysis': layout_analysis,
                'accessibility': accessibility_analysis,
                'visualizations': visualization_data,
                'recommendations': recommendations,
                'processing_metadata': processing_metadata,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating comprehensive report: {str(e)}")
            return {
                'error': str(e),
                'partial_results': {},
                'generated_at': datetime.now().isoformat()
            }
    
    def _analyze_document_structure(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze document structure and hierarchy"""
        structure = {
            'total_blocks': len(content_blocks),
            'block_types': Counter(),
            'heading_hierarchy': [],
            'content_distribution': {},
            'reading_flow_score': 0.0
        }
        
        heading_levels = []
        current_level = 0
        
        for i, block in enumerate(content_blocks):
            block_type = block.get('type', 'unknown')
            classified_type = block.get('classified_type', block_type)
            
            structure['block_types'][classified_type] += 1
            
            # Analyze heading hierarchy
            if classified_type == 'heading':
                text = block.get('text', '')
                level = self._estimate_heading_level(text, block)
                heading_levels.append(level)
                
                structure['heading_hierarchy'].append({
                    'level': level,
                    'text': text[:100],
                    'position': i
                })
        
        # Calculate content distribution percentages
        total_blocks = len(content_blocks)
        if total_blocks > 0:
            for block_type, count in structure['block_types'].items():
                structure['content_distribution'][block_type] = round(
                    (count / total_blocks) * 100, 2
                )
        
        # Calculate reading flow score
        structure['reading_flow_score'] = self._calculate_reading_flow_score(
            content_blocks, heading_levels
        )
        
        # Analyze structural completeness
        structure['structural_completeness'] = self._analyze_structural_completeness(
            structure['block_types']
        )
        
        return structure
    
    def _analyze_content_quality(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze content quality metrics"""
        quality = {
            'confidence_metrics': {},
            'text_quality': {},
            'ocr_accuracy_indicators': {},
            'content_consistency': {}
        }
        
        confidences = []
        text_lengths = []
        word_counts = []
        
        for block in content_blocks:
            # Collect confidence scores
            if 'confidence' in block:
                confidences.append(block['confidence'])
            
            # Analyze text quality
            if block.get('type') == 'text' and block.get('text'):
                text = block['text']
                text_lengths.append(len(text))
                word_counts.append(len(text.split()))
        
        # Calculate confidence metrics
        if confidences:
            quality['confidence_metrics'] = {
                'average_confidence': round(sum(confidences) / len(confidences), 2),
                'min_confidence': min(confidences),
                'max_confidence': max(confidences),
                'confidence_std': round(self._calculate_std(confidences), 2),
                'low_confidence_blocks': len([c for c in confidences if c < 0.7])
            }
        
        # Calculate text quality metrics
        if text_lengths:
            quality['text_quality'] = {
                'average_text_length': round(sum(text_lengths) / len(text_lengths), 2),
                'total_characters': sum(text_lengths),
                'average_words_per_block': round(sum(word_counts) / len(word_counts), 2),
                'total_words': sum(word_counts),
                'very_short_blocks': len([l for l in text_lengths if l < 20]),
                'very_long_blocks': len([l for l in text_lengths if l > 1000])
            }
        
        # Analyze OCR accuracy indicators
        quality['ocr_accuracy_indicators'] = self._analyze_ocr_accuracy_indicators(
            content_blocks
        )
        
        # Analyze content consistency
        quality['content_consistency'] = self._analyze_content_consistency(
            content_blocks
        )
        
        return quality
    
    def _analyze_layout_complexity(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze layout complexity and structure"""
        layout = {
            'spatial_distribution': {},
            'reading_order_quality': 0.0,
            'column_detection': {},
            'element_overlap': {},
            'layout_consistency': {}
        }
        
        # Analyze spatial distribution
        positioned_blocks = [b for b in content_blocks if 'bbox' in b and b['bbox']]
        
        if positioned_blocks:
            layout['spatial_distribution'] = self._analyze_spatial_distribution(
                positioned_blocks
            )
            layout['column_detection'] = self._detect_column_layout(positioned_blocks)
            layout['element_overlap'] = self._analyze_element_overlap(positioned_blocks)
            layout['reading_order_quality'] = self._assess_reading_order_quality(
                positioned_blocks
            )
        
        # Analyze layout consistency
        layout['layout_consistency'] = self._analyze_layout_consistency(content_blocks)
        
        return layout
    
    def _analyze_accessibility(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze document accessibility features"""
        accessibility = {
            'heading_structure': {},
            'reading_order': {},
            'alt_text_coverage': {},
            'color_contrast': {},
            'accessibility_score': 0.0
        }
        
        # Analyze heading structure for accessibility
        headings = [b for b in content_blocks 
                   if b.get('classified_type') == 'heading']
        
        accessibility['heading_structure'] = {
            'total_headings': len(headings),
            'has_h1': any(self._estimate_heading_level(h.get('text', ''), h) == 1 
                         for h in headings),
            'heading_sequence_valid': self._validate_heading_sequence(headings),
            'descriptive_headings': self._count_descriptive_headings(headings)
        }
        
        # Analyze reading order
        accessibility['reading_order'] = {
            'logical_flow': self._assess_logical_flow(content_blocks),
            'skip_navigation': self._check_skip_navigation(content_blocks)
        }
        
        # Analyze images for alt text
        images = [b for b in content_blocks if b.get('type') == 'image']
        accessibility['alt_text_coverage'] = {
            'total_images': len(images),
            'images_with_text': len([i for i in images if i.get('text')]),
            'coverage_percentage': (
                len([i for i in images if i.get('text')]) / len(images) * 100 
                if images else 100
            )
        }
        
        # Calculate overall accessibility score
        accessibility['accessibility_score'] = self._calculate_accessibility_score(
            accessibility
        )
        
        return accessibility
    
    def _create_visualization_data(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create data for visualizations"""
        viz_data = {
            'content_type_distribution': {},
            'confidence_distribution': [],
            'spatial_heatmap': [],
            'reading_flow_map': [],
            'language_distribution': {}
        }
        
        # Content type distribution
        type_counts = Counter(
            block.get('classified_type', block.get('type', 'unknown'))
            for block in content_blocks
        )
        viz_data['content_type_distribution'] = dict(type_counts)
        
        # Confidence distribution
        confidences = [block.get('confidence', 0) for block in content_blocks 
                      if 'confidence' in block]
        if confidences:
            # Create histogram data
            bins = [0, 0.3, 0.5, 0.7, 0.8, 0.9, 1.0]
            hist_data = []
            for i in range(len(bins) - 1):
                count = len([c for c in confidences 
                           if bins[i] <= c < bins[i + 1]])
                hist_data.append({
                    'range': f"{bins[i]}-{bins[i+1]}",
                    'count': count
                })
            viz_data['confidence_distribution'] = hist_data
        
        # Spatial heatmap data
        positioned_blocks = [b for b in content_blocks 
                           if 'bbox' in b and b['bbox']]
        if positioned_blocks:
            viz_data['spatial_heatmap'] = self._create_spatial_heatmap_data(
                positioned_blocks
            )
        
        return viz_data
    
    def _generate_recommendations(self, structure: Dict, quality: Dict, 
                                layout: Dict, accessibility: Dict) -> List[Dict[str, Any]]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Structure recommendations
        if structure['reading_flow_score'] < 0.7:
            recommendations.append({
                'category': 'Structure',
                'priority': 'High',
                'issue': 'Poor reading flow detected',
                'recommendation': 'Review document layout and consider reorganizing content blocks',
                'impact': 'Improves document comprehension and accessibility'
            })
        
        # Quality recommendations
        if quality.get('confidence_metrics', {}).get('average_confidence', 1.0) < 0.8:
            recommendations.append({
                'category': 'Quality',
                'priority': 'Medium',
                'issue': 'Low OCR confidence detected',
                'recommendation': 'Review low-confidence text blocks and consider re-processing with higher resolution',
                'impact': 'Improves text accuracy and reliability'
            })
        
        # Layout recommendations
        if layout.get('reading_order_quality', 1.0) < 0.6:
            recommendations.append({
                'category': 'Layout',
                'priority': 'Medium',
                'issue': 'Complex layout may affect reading order',
                'recommendation': 'Verify reading order is correct for complex multi-column layouts',
                'impact': 'Ensures proper content flow and understanding'
            })
        
        # Accessibility recommendations
        if accessibility.get('accessibility_score', 1.0) < 0.8:
            recommendations.append({
                'category': 'Accessibility',
                'priority': 'High',
                'issue': 'Accessibility features could be improved',
                'recommendation': 'Add proper heading hierarchy and image descriptions',
                'impact': 'Makes document accessible to users with disabilities'
            })
        
        return recommendations
    
    # Helper methods
    def _estimate_heading_level(self, text: str, block: Dict[str, Any]) -> int:
        """Estimate heading level"""
        if re.match(r'^\d+\.\s', text):
            return 2
        elif re.match(r'^\d+\.\d+\s', text):
            return 3
        elif text.isupper() and len(text) < 50:
            return 1
        return 2
    
    def _calculate_std(self, values: List[float]) -> float:
        """Calculate standard deviation"""
        if len(values) <= 1:
            return 0.0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance ** 0.5
    
    def _calculate_reading_flow_score(self, content_blocks: List[Dict[str, Any]], 
                                    heading_levels: List[int]) -> float:
        """Calculate reading flow quality score"""
        if not content_blocks:
            return 0.0
        
        score = 1.0
        
        # Penalize for missing headings
        text_blocks = len([b for b in content_blocks 
                          if b.get('type') == 'text'])
        heading_blocks = len([b for b in content_blocks 
                            if b.get('classified_type') == 'heading'])
        
        if text_blocks > 10 and heading_blocks == 0:
            score -= 0.3
        
        # Penalize for erratic heading levels
        if len(heading_levels) > 1:
            level_jumps = sum(1 for i in range(1, len(heading_levels))
                            if abs(heading_levels[i] - heading_levels[i-1]) > 2)
            score -= level_jumps * 0.1
        
        return max(0.0, score)
    
    def _analyze_structural_completeness(self, block_types: Counter) -> Dict[str, Any]:
        """Analyze structural completeness of document"""
        completeness = {
            'has_headings': 'heading' in block_types,
            'has_paragraphs': 'paragraph' in block_types,
            'has_lists': 'list_item' in block_types,
            'has_tables': 'table' in block_types,
            'has_images': 'image' in block_types,
            'completeness_score': 0.0
        }
        
        # Calculate completeness score
        score = 0.0
        if completeness['has_headings']: score += 0.3
        if completeness['has_paragraphs']: score += 0.4
        if completeness['has_lists']: score += 0.1
        if completeness['has_tables']: score += 0.1
        if completeness['has_images']: score += 0.1
        
        completeness['completeness_score'] = round(score, 2)
        
        return completeness
    
    def _analyze_ocr_accuracy_indicators(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze indicators of OCR accuracy"""
        indicators = {
            'garbled_text_blocks': 0,
            'very_short_blocks': 0,
            'unusual_characters': 0,
            'potential_errors': []
        }
        
        for block in content_blocks:
            if block.get('type') == 'text' and block.get('text'):
                text = block['text']
                
                # Check for very short blocks
                if len(text.strip()) < 3:
                    indicators['very_short_blocks'] += 1
                
                # Check for garbled text (high ratio of non-alphabetic characters)
                if len(text) > 10:
                    alpha_ratio = sum(1 for c in text if c.isalpha()) / len(text)
                    if alpha_ratio < 0.5:
                        indicators['garbled_text_blocks'] += 1
                        indicators['potential_errors'].append({
                            'type': 'garbled_text',
                            'text_sample': text[:50],
                            'alpha_ratio': round(alpha_ratio, 2)
                        })
                
                # Check for unusual character patterns
                unusual_patterns = re.findall(r'[^\w\s\.,!?;:()"\'-]+', text)
                if unusual_patterns:
                    indicators['unusual_characters'] += len(unusual_patterns)
        
        return indicators
    
    def _analyze_content_consistency(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze content consistency across blocks"""
        consistency = {
            'font_consistency': {},
            'language_consistency': {},
            'format_consistency': {}
        }
        
        # Analyze font consistency
        font_sizes = []
        for block in content_blocks:
            font_info = block.get('font_info', {})
            if font_info and 'sizes' in font_info:
                font_sizes.extend(font_info['sizes'])
        
        if font_sizes:
            consistency['font_consistency'] = {
                'unique_sizes': len(set(font_sizes)),
                'size_variation': max(font_sizes) - min(font_sizes) if font_sizes else 0,
                'consistent_sizing': len(set(font_sizes)) <= 5  # Reasonable number of sizes
            }
        
        return consistency
    
    def _analyze_spatial_distribution(self, positioned_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze spatial distribution of content"""
        if not positioned_blocks:
            return {}
        
        x_positions = []
        y_positions = []
        
        for block in positioned_blocks:
            bbox = block['bbox']
            if len(bbox) >= 4:
                x_positions.append(bbox[0])  # left
                y_positions.append(bbox[1])  # top
        
        return {
            'x_range': max(x_positions) - min(x_positions) if x_positions else 0,
            'y_range': max(y_positions) - min(y_positions) if y_positions else 0,
            'content_density': len(positioned_blocks) / (
                (max(x_positions) - min(x_positions) + 1) * 
                (max(y_positions) - min(y_positions) + 1)
            ) if x_positions and y_positions else 0
        }
    
    def _detect_column_layout(self, positioned_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect column layout"""
        if not positioned_blocks:
            return {'column_count': 1, 'layout_type': 'single_column'}
        
        x_centers = []
        for block in positioned_blocks:
            bbox = block['bbox']
            if len(bbox) >= 4:
                center_x = (bbox[0] + bbox[2]) / 2
                x_centers.append(center_x)
        
        if not x_centers:
            return {'column_count': 1, 'layout_type': 'single_column'}
        
        # Simple column detection based on X position clustering
        x_centers.sort()
        gaps = []
        for i in range(1, len(x_centers)):
            gap = x_centers[i] - x_centers[i-1]
            if gap > 50:  # Threshold for column separation
                gaps.append(gap)
        
        column_count = len(gaps) + 1 if gaps else 1
        
        return {
            'column_count': min(column_count, 4),  # Cap at 4 columns
            'layout_type': 'multi_column' if column_count > 1 else 'single_column',
            'detected_gaps': len(gaps)
        }
    
    def _analyze_element_overlap(self, positioned_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze element overlap"""
        overlaps = 0
        total_comparisons = 0
        
        for i in range(len(positioned_blocks)):
            for j in range(i + 1, len(positioned_blocks)):
                total_comparisons += 1
                
                bbox1 = positioned_blocks[i]['bbox']
                bbox2 = positioned_blocks[j]['bbox']
                
                if len(bbox1) >= 4 and len(bbox2) >= 4:
                    # Check for overlap
                    if not (bbox1[2] <= bbox2[0] or bbox2[2] <= bbox1[0] or
                           bbox1[3] <= bbox2[1] or bbox2[3] <= bbox1[1]):
                        overlaps += 1
        
        return {
            'total_overlaps': overlaps,
            'overlap_percentage': (overlaps / total_comparisons * 100) if total_comparisons > 0 else 0
        }
    
    def _assess_reading_order_quality(self, positioned_blocks: List[Dict[str, Any]]) -> float:
        """Assess reading order quality"""
        if len(positioned_blocks) <= 1:
            return 1.0
        
        # Sort by expected reading order (top-to-bottom, left-to-right)
        sorted_blocks = sorted(positioned_blocks, 
                             key=lambda b: (b['bbox'][1], b['bbox'][0]))
        
        # Compare with original order
        original_order = list(range(len(positioned_blocks)))
        sorted_order = [positioned_blocks.index(block) for block in sorted_blocks]
        
        # Calculate order similarity (simplified)
        order_score = 1.0
        for i in range(len(sorted_order) - 1):
            if sorted_order[i] > sorted_order[i + 1]:
                order_score -= 0.1
        
        return max(0.0, order_score)
    
    def _analyze_layout_consistency(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze layout consistency"""
        return {
            'margin_consistency': True,  # Placeholder
            'spacing_consistency': True,  # Placeholder
            'alignment_consistency': True  # Placeholder
        }
    
    def _validate_heading_sequence(self, headings: List[Dict[str, Any]]) -> bool:
        """Validate heading level sequence"""
        if not headings:
            return True
        
        levels = [self._estimate_heading_level(h.get('text', ''), h) for h in headings]
        
        # Check if sequence is logical (no level jumps > 1)
        for i in range(1, len(levels)):
            if levels[i] - levels[i-1] > 1:
                return False
        
        return True
    
    def _count_descriptive_headings(self, headings: List[Dict[str, Any]]) -> int:
        """Count descriptive headings"""
        descriptive = 0
        for heading in headings:
            text = heading.get('text', '')
            if len(text.split()) >= 2 and not re.match(r'^\d+\.?\s*$', text):
                descriptive += 1
        return descriptive
    
    def _assess_logical_flow(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess logical content flow"""
        return {
            'has_introduction': False,  # Placeholder
            'has_conclusion': False,    # Placeholder
            'logical_progression': True  # Placeholder
        }
    
    def _check_skip_navigation(self, content_blocks: List[Dict[str, Any]]) -> bool:
        """Check for skip navigation elements"""
        return False  # Placeholder
    
    def _calculate_accessibility_score(self, accessibility: Dict[str, Any]) -> float:
        """Calculate overall accessibility score"""
        score = 0.0
        
        # Heading structure score
        heading_struct = accessibility.get('heading_structure', {})
        if heading_struct.get('has_h1', False):
            score += 0.3
        if heading_struct.get('heading_sequence_valid', False):
            score += 0.2
        
        # Alt text coverage score
        alt_text = accessibility.get('alt_text_coverage', {})
        coverage = alt_text.get('coverage_percentage', 0)
        score += (coverage / 100) * 0.3
        
        # Reading order score
        score += 0.2  # Placeholder
        
        return round(min(1.0, score), 2)
    
    def _create_spatial_heatmap_data(self, positioned_blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create spatial heatmap data"""
        heatmap_data = []
        
        for block in positioned_blocks:
            bbox = block['bbox']
            if len(bbox) >= 4:
                heatmap_data.append({
                    'x': bbox[0],
                    'y': bbox[1],
                    'width': bbox[2] - bbox[0],
                    'height': bbox[3] - bbox[1],
                    'type': block.get('classified_type', 'unknown'),
                    'confidence': block.get('confidence', 0.5)
                })
        
        return heatmap_data