import logging
from typing import Dict, List, Any, Tuple
import numpy as np
import cv2
from PIL import Image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LayoutAnalyzer:
    """Advanced document layout analysis"""
    
    def __init__(self):
        self.initialized = False
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize layout analysis models"""
        try:
            # Try to initialize layoutparser
            try:
                import layoutparser as lp
                
                # Use a pre-trained model for document layout detection
                self.model = lp.Detectron2LayoutModel(
                    'lp://PubLayNet/faster_rcnn_R_50_FPN_3x/config',
                    extra_config=["MODEL.ROI_HEADS.SCORE_THRESH_TEST", 0.8],
                    label_map={0: "Text", 1: "Title", 2: "List", 3: "Table", 4: "Figure"}
                )
                self.use_layoutparser = True
                logger.info("LayoutParser initialized successfully")
                
            except ImportError:
                logger.warning("LayoutParser not available, using OpenCV-based analysis")
                self.use_layoutparser = False
                self.model = None
            except Exception as e:
                logger.warning(f"LayoutParser initialization failed: {str(e)}, using OpenCV fallback")
                self.use_layoutparser = False
                self.model = None
            
            self.initialized = True
            
        except Exception as e:
            logger.error(f"Error initializing layout analyzer: {str(e)}")
            self.use_layoutparser = False
            self.model = None
            self.initialized = True
    
    def analyze_layout(self, image: Any) -> Dict[str, Any]:
        """
        Analyze document layout and identify regions
        
        Args:
            image: Input image (PIL Image, numpy array, or file path)
            
        Returns:
            Dictionary containing layout analysis results
        """
        try:
            # Convert image to appropriate format
            processed_image = self._preprocess_image(image)
            
            if self.use_layoutparser:
                return self._analyze_with_layoutparser(processed_image)
            else:
                return self._analyze_with_opencv(processed_image)
                
        except Exception as e:
            logger.error(f"Error in layout analysis: {str(e)}")
            return {
                'regions': [],
                'reading_order': [],
                'page_structure': {},
                'error': str(e)
            }
    
    def _preprocess_image(self, image: Any) -> np.ndarray:
        """Preprocess image for layout analysis"""
        try:
            # Convert to numpy array if needed
            if isinstance(image, str):
                image = cv2.imread(image)
            elif isinstance(image, Image.Image):
                image = np.array(image)
            
            # Ensure RGB format
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            return image
            
        except Exception as e:
            logger.error(f"Error preprocessing image for layout: {str(e)}")
            return image
    
    def _analyze_with_layoutparser(self, image: np.ndarray) -> Dict[str, Any]:
        """Analyze layout using LayoutParser"""
        try:
            import layoutparser as lp
            
            # Detect layout elements
            layout = self.model.detect(image)
            
            regions = []
            for element in layout:
                # Convert to our standard format
                x1, y1, x2, y2 = element.coordinates
                bbox = [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
                
                # Map label to our classification system
                element_type = self._map_layoutparser_label(element.type)
                
                region = {
                    'bbox': bbox,
                    'type': element_type,
                    'confidence': getattr(element, 'score', 0.8),
                    'reading_order': len(regions),  # Simple ordering for now
                    'area': (x2 - x1) * (y2 - y1),
                    'center': [(x1 + x2) / 2, (y1 + y2) / 2]
                }
                
                regions.append(region)
            
            # Sort regions by reading order (top-to-bottom, left-to-right)
            regions = self._sort_reading_order(regions)
            
            # Analyze page structure
            page_structure = self._analyze_page_structure(regions, image.shape)
            
            return {
                'regions': regions,
                'reading_order': [i for i in range(len(regions))],
                'page_structure': page_structure,
                'total_regions': len(regions),
                'method': 'LayoutParser'
            }
            
        except Exception as e:
            logger.error(f"Error with LayoutParser analysis: {str(e)}")
            return self._analyze_with_opencv(image)
    
    def _analyze_with_opencv(self, image: np.ndarray) -> Dict[str, Any]:
        """Analyze layout using OpenCV-based methods"""
        try:
            # Convert to grayscale for processing
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            regions = []
            
            # Text region detection
            text_regions = self._detect_text_regions_opencv(gray)
            regions.extend(text_regions)
            
            # Table detection
            table_regions = self._detect_tables_opencv(gray)
            regions.extend(table_regions)
            
            # Image/figure detection
            figure_regions = self._detect_figures_opencv(gray)
            regions.extend(figure_regions)
            
            # Remove overlapping regions
            regions = self._remove_overlapping_regions(regions)
            
            # Sort by reading order
            regions = self._sort_reading_order(regions)
            
            # Analyze page structure
            page_structure = self._analyze_page_structure(regions, image.shape)
            
            return {
                'regions': regions,
                'reading_order': [i for i in range(len(regions))],
                'page_structure': page_structure,
                'total_regions': len(regions),
                'method': 'OpenCV'
            }
            
        except Exception as e:
            logger.error(f"Error with OpenCV layout analysis: {str(e)}")
            return {
                'regions': [],
                'reading_order': [],
                'page_structure': {},
                'error': str(e)
            }
    
    def _detect_text_regions_opencv(self, gray: np.ndarray) -> List[Dict[str, Any]]:
        """Detect text regions using OpenCV"""
        try:
            regions = []
            
            # Use MSER for text detection
            mser = cv2.MSER_create(
                _min_area=100,
                _max_area=gray.shape[0] * gray.shape[1] // 4
            )
            
            regions_mser, _ = mser.detectRegions(gray)
            
            for region in regions_mser:
                x, y, w, h = cv2.boundingRect(region.reshape(-1, 1, 2))
                
                # Filter by size and aspect ratio
                aspect_ratio = w / h if h > 0 else 0
                
                if (w > 20 and h > 10 and 
                    w < gray.shape[1] * 0.9 and h < gray.shape[0] * 0.9 and
                    0.1 < aspect_ratio < 20):
                    
                    bbox = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
                    
                    # Classify as heading or paragraph based on characteristics
                    region_type = self._classify_text_region(gray[y:y+h, x:x+w], w, h)
                    
                    regions.append({
                        'bbox': bbox,
                        'type': region_type,
                        'confidence': 0.7,
                        'area': w * h,
                        'center': [x + w/2, y + h/2],
                        'aspect_ratio': aspect_ratio
                    })
            
            return regions
            
        except Exception as e:
            logger.error(f"Error detecting text regions: {str(e)}")
            return []
    
    def _detect_tables_opencv(self, gray: np.ndarray) -> List[Dict[str, Any]]:
        """Detect table regions using OpenCV"""
        try:
            regions = []
            
            # Detect horizontal and vertical lines
            horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
            vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
            
            # Detect horizontal lines
            horizontal_lines = cv2.morphologyEx(gray, cv2.MORPH_OPEN, horizontal_kernel)
            horizontal_lines = cv2.dilate(horizontal_lines, horizontal_kernel, iterations=2)
            
            # Detect vertical lines
            vertical_lines = cv2.morphologyEx(gray, cv2.MORPH_OPEN, vertical_kernel)
            vertical_lines = cv2.dilate(vertical_lines, vertical_kernel, iterations=2)
            
            # Combine lines to find table-like structures
            table_mask = cv2.addWeighted(horizontal_lines, 0.5, vertical_lines, 0.5, 0.0)
            
            # Find contours
            contours, _ = cv2.findContours(table_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size and aspect ratio
                if (w > 100 and h > 50 and 
                    w * h > 5000 and  # Minimum area
                    0.5 < w/h < 10):  # Reasonable aspect ratio for tables
                    
                    bbox = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
                    
                    regions.append({
                        'bbox': bbox,
                        'type': 'table',
                        'confidence': 0.6,
                        'area': w * h,
                        'center': [x + w/2, y + h/2]
                    })
            
            return regions
            
        except Exception as e:
            logger.error(f"Error detecting tables: {str(e)}")
            return []
    
    def _detect_figures_opencv(self, gray: np.ndarray) -> List[Dict[str, Any]]:
        """Detect figure/image regions using OpenCV"""
        try:
            regions = []
            
            # Use edge detection to find figure boundaries
            edges = cv2.Canny(gray, 50, 150)
            
            # Dilate edges to connect nearby components
            kernel = np.ones((5,5), np.uint8)
            dilated = cv2.dilate(edges, kernel, iterations=2)
            
            # Find contours
            contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size - figures are usually larger
                if (w > 80 and h > 80 and 
                    w * h > 10000 and  # Minimum area for figures
                    w < gray.shape[1] * 0.8 and h < gray.shape[0] * 0.8):
                    
                    bbox = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
                    
                    # Try to classify as chart vs image
                    figure_type = self._classify_figure_type(gray[y:y+h, x:x+w])
                    
                    regions.append({
                        'bbox': bbox,
                        'type': figure_type,
                        'confidence': 0.5,
                        'area': w * h,
                        'center': [x + w/2, y + h/2]
                    })
            
            return regions
            
        except Exception as e:
            logger.error(f"Error detecting figures: {str(e)}")
            return []
    
    def _classify_text_region(self, region: np.ndarray, width: int, height: int) -> str:
        """Classify text region as heading, paragraph, etc."""
        try:
            # Simple heuristics for classification
            aspect_ratio = width / height if height > 0 else 0
            area = width * height
            
            # Very wide and short regions are likely headings
            if aspect_ratio > 8 and height < 50:
                return 'heading'
            
            # Large regions are likely paragraphs
            if area > 10000:
                return 'paragraph'
            
            # Medium-sized regions could be subheadings
            if 3 < aspect_ratio < 8 and height < 100:
                return 'subheading'
            
            return 'paragraph'
            
        except Exception:
            return 'paragraph'
    
    def _classify_figure_type(self, region: np.ndarray) -> str:
        """Classify figure as chart, image, etc."""
        try:
            # Simple heuristics - in a real implementation, 
            # you'd use more sophisticated image analysis
            
            # Check for regular patterns (might indicate charts)
            edges = cv2.Canny(region, 50, 150)
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=50)
            
            if lines is not None and len(lines) > 10:
                return 'chart'  # Many lines suggest a chart or graph
            else:
                return 'figure'  # General figure/image
                
        except Exception:
            return 'figure'
    
    def _remove_overlapping_regions(self, regions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove overlapping regions, keeping the most confident ones"""
        try:
            if len(regions) <= 1:
                return regions
            
            # Sort by confidence descending
            sorted_regions = sorted(regions, key=lambda x: x.get('confidence', 0), reverse=True)
            
            filtered_regions = []
            for region in sorted_regions:
                overlap_found = False
                
                for existing in filtered_regions:
                    if self._calculate_overlap(region['bbox'], existing['bbox']) > 0.5:
                        overlap_found = True
                        break
                
                if not overlap_found:
                    filtered_regions.append(region)
            
            return filtered_regions
            
        except Exception as e:
            logger.error(f"Error removing overlapping regions: {str(e)}")
            return regions
    
    def _calculate_overlap(self, bbox1: List[List[float]], bbox2: List[List[float]]) -> float:
        """Calculate overlap ratio between two bounding boxes"""
        try:
            # Extract coordinates
            x1_min, y1_min = min(point[0] for point in bbox1), min(point[1] for point in bbox1)
            x1_max, y1_max = max(point[0] for point in bbox1), max(point[1] for point in bbox1)
            
            x2_min, y2_min = min(point[0] for point in bbox2), min(point[1] for point in bbox2)
            x2_max, y2_max = max(point[0] for point in bbox2), max(point[1] for point in bbox2)
            
            # Calculate intersection
            x_overlap = max(0, min(x1_max, x2_max) - max(x1_min, x2_min))
            y_overlap = max(0, min(y1_max, y2_max) - max(y1_min, y2_min))
            intersection = x_overlap * y_overlap
            
            # Calculate areas
            area1 = (x1_max - x1_min) * (y1_max - y1_min)
            area2 = (x2_max - x2_min) * (y2_max - y2_min)
            union = area1 + area2 - intersection
            
            return intersection / union if union > 0 else 0
            
        except Exception:
            return 0
    
    def _sort_reading_order(self, regions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort regions by reading order (top-to-bottom, left-to-right)"""
        try:
            # Sort by y-coordinate first (top to bottom), then by x-coordinate (left to right)
            sorted_regions = sorted(regions, key=lambda r: (r['center'][1], r['center'][0]))
            
            # Update reading order
            for i, region in enumerate(sorted_regions):
                region['reading_order'] = i
            
            return sorted_regions
            
        except Exception as e:
            logger.error(f"Error sorting reading order: {str(e)}")
            return regions
    
    def _analyze_page_structure(self, regions: List[Dict[str, Any]], image_shape: Tuple[int, ...]) -> Dict[str, Any]:
        """Analyze overall page structure"""
        try:
            height, width = image_shape[:2]
            
            structure = {
                'page_dimensions': {'width': width, 'height': height},
                'column_count': self._estimate_columns(regions, width),
                'margin_info': self._estimate_margins(regions, width, height),
                'region_distribution': self._analyze_region_distribution(regions),
                'text_density': self._calculate_text_density(regions, width * height)
            }
            
            return structure
            
        except Exception as e:
            logger.error(f"Error analyzing page structure: {str(e)}")
            return {}
    
    def _estimate_columns(self, regions: List[Dict[str, Any]], page_width: int) -> int:
        """Estimate number of columns in the document"""
        try:
            if not regions:
                return 1
            
            # Group regions by vertical position
            text_regions = [r for r in regions if r['type'] in ['paragraph', 'heading', 'subheading']]
            
            if not text_regions:
                return 1
            
            # Find distinct x-positions of text regions
            x_positions = [r['center'][0] for r in text_regions]
            x_positions.sort()
            
            # Simple clustering to find columns
            columns = []
            tolerance = page_width * 0.1  # 10% tolerance
            
            for x in x_positions:
                placed = False
                for col_center in columns:
                    if abs(x - col_center) < tolerance:
                        placed = True
                        break
                if not placed:
                    columns.append(x)
            
            return max(1, len(columns))
            
        except Exception:
            return 1
    
    def _estimate_margins(self, regions: List[Dict[str, Any]], width: int, height: int) -> Dict[str, float]:
        """Estimate page margins"""
        try:
            if not regions:
                return {'top': 0, 'bottom': 0, 'left': 0, 'right': 0}
            
            # Find extreme positions
            min_x = min(min(point[0] for point in r['bbox']) for r in regions)
            max_x = max(max(point[0] for point in r['bbox']) for r in regions)
            min_y = min(min(point[1] for point in r['bbox']) for r in regions)
            max_y = max(max(point[1] for point in r['bbox']) for r in regions)
            
            return {
                'top': min_y,
                'bottom': height - max_y,
                'left': min_x,
                'right': width - max_x
            }
            
        except Exception:
            return {'top': 0, 'bottom': 0, 'left': 0, 'right': 0}
    
    def _analyze_region_distribution(self, regions: List[Dict[str, Any]]) -> Dict[str, int]:
        """Analyze distribution of different region types"""
        distribution = {}
        for region in regions:
            region_type = region.get('type', 'unknown')
            distribution[region_type] = distribution.get(region_type, 0) + 1
        return distribution
    
    def _calculate_text_density(self, regions: List[Dict[str, Any]], page_area: int) -> float:
        """Calculate text density on the page"""
        try:
            text_regions = [r for r in regions if r['type'] in ['paragraph', 'heading', 'subheading']]
            total_text_area = sum(r['area'] for r in text_regions)
            return total_text_area / page_area if page_area > 0 else 0
        except Exception:
            return 0
    
    def _map_layoutparser_label(self, label: str) -> str:
        """Map LayoutParser labels to our classification system"""
        mapping = {
            'Text': 'paragraph',
            'Title': 'heading',
            'List': 'list',
            'Table': 'table',
            'Figure': 'figure'
        }
        return mapping.get(label, 'paragraph')
