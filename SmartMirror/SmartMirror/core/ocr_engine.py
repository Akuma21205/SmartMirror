import logging
from typing import Dict, List, Optional, Any
import numpy as np
import cv2
from PIL import Image
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OCREngine:
    """Advanced OCR engine using PaddleOCR and EasyOCR"""
    
    def __init__(self):
        self.paddle_ocr = None
        self.easy_ocr = None
        self._initialize_engines()
    
    def _initialize_engines(self):
        """Initialize OCR engines"""
        try:
            # Initialize PaddleOCR
            try:
                import paddleocr
                self.paddle_ocr = paddleocr.PaddleOCR(
                    use_angle_cls=True,
                    lang='en',  # Default language, will be updated per request
                    show_log=False,
                    use_gpu=False  # Will be updated based on settings
                )
                logger.info("PaddleOCR initialized successfully")
            except ImportError:
                logger.warning("PaddleOCR not available, falling back to alternative")
                self.paddle_ocr = None
            except Exception as e:
                logger.warning(f"PaddleOCR initialization failed: {str(e)}")
                self.paddle_ocr = None
            
            # Initialize EasyOCR as backup
            try:
                import easyocr
                self.easy_ocr = easyocr.Reader(['en'], gpu=False)
                logger.info("EasyOCR initialized successfully")
            except ImportError:
                logger.warning("EasyOCR not available")
                self.easy_ocr = None
            except Exception as e:
                logger.warning(f"EasyOCR initialization failed: {str(e)}")
                self.easy_ocr = None
            
            # Fallback to Tesseract if available
            if not self.paddle_ocr and not self.easy_ocr:
                try:
                    import pytesseract
                    self.tesseract_available = True
                    logger.info("Tesseract available as fallback")
                except ImportError:
                    logger.warning("Tesseract not available")
                    self.tesseract_available = False
            else:
                self.tesseract_available = False
            
        except Exception as e:
            logger.error(f"Error initializing OCR engines: {str(e)}")
            self.paddle_ocr = None
            self.easy_ocr = None
            self.tesseract_available = False
    
    def extract_text(self, image: Any, confidence_threshold: float = 0.7, 
                    use_gpu: bool = False, languages: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Extract text from image using the best available OCR engine
        
        Args:
            image: Input image (PIL Image, numpy array, or file path)
            confidence_threshold: Minimum confidence threshold for text detection
            use_gpu: Whether to use GPU acceleration
            languages: List of languages to detect
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            # Convert image to appropriate format
            processed_image = self._preprocess_image(image)
            
            # Try PaddleOCR first
            if self.paddle_ocr:
                return self._extract_with_paddle(processed_image, confidence_threshold, use_gpu, languages)
            
            # Fall back to EasyOCR
            elif self.easy_ocr:
                return self._extract_with_easy_ocr(processed_image, confidence_threshold, languages)
            
            # Final fallback to Tesseract
            elif hasattr(self, 'tesseract_available') and self.tesseract_available:
                return self._extract_with_tesseract(processed_image, confidence_threshold)
            
            else:
                return {
                    'text': '',
                    'confidence': 0.0,
                    'word_boxes': [],
                    'error': 'No OCR engine available'
                }
                
        except Exception as e:
            logger.error(f"Error in text extraction: {str(e)}")
            return {
                'text': '',
                'confidence': 0.0,
                'word_boxes': [],
                'error': str(e)
            }
    
    def _preprocess_image(self, image: Any) -> np.ndarray:
        """Preprocess image for better OCR results"""
        try:
            # Convert to numpy array if needed
            if isinstance(image, str):
                image = cv2.imread(image)
            elif isinstance(image, Image.Image):
                image = np.array(image)
            
            # Convert to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Image enhancement
            image = self._enhance_for_ocr(image)
            
            return image
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            return image
    
    def _enhance_for_ocr(self, image: np.ndarray) -> np.ndarray:
        """Apply image enhancements for better OCR accuracy"""
        try:
            # Convert to grayscale for processing
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            # Noise reduction
            denoised = cv2.medianBlur(gray, 3)
            
            # Contrast enhancement
            enhanced = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)).apply(denoised)
            
            # Sharpening
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            sharpened = cv2.filter2D(enhanced, -1, kernel)
            
            # Convert back to RGB for consistency
            if len(image.shape) == 3:
                return cv2.cvtColor(sharpened, cv2.COLOR_GRAY2RGB)
            else:
                return sharpened
                
        except Exception as e:
            logger.error(f"Error enhancing image: {str(e)}")
            return image
    
    def _extract_with_paddle(self, image: np.ndarray, confidence_threshold: float, 
                           use_gpu: bool, languages: Optional[List[str]]) -> Dict[str, Any]:
        """Extract text using PaddleOCR"""
        try:
            # Update GPU setting if needed
            if use_gpu != (self.paddle_ocr.use_gpu if hasattr(self.paddle_ocr, 'use_gpu') else False):
                from paddleocr import PaddleOCR
                lang = languages[0] if languages else 'en'
                self.paddle_ocr = PaddleOCR(
                    use_angle_cls=True,
                    lang=lang,
                    show_log=False,
                    use_gpu=use_gpu
                )
            
            # Perform OCR
            result = self.paddle_ocr.ocr(image, cls=True)
            
            if not result or not result[0]:
                return {
                    'text': '',
                    'confidence': 0.0,
                    'word_boxes': []
                }
            
            # Process results
            text_lines = []
            word_boxes = []
            confidences = []
            
            for line in result[0]:
                if line:
                    bbox, (text, confidence) = line
                    
                    if confidence >= confidence_threshold:
                        text_lines.append(text)
                        word_boxes.append({
                            'text': text,
                            'bbox': bbox,
                            'confidence': confidence
                        })
                        confidences.append(confidence)
            
            full_text = '\n'.join(text_lines)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            return {
                'text': full_text,
                'confidence': avg_confidence,
                'word_boxes': word_boxes,
                'engine': 'PaddleOCR'
            }
            
        except Exception as e:
            logger.error(f"Error with PaddleOCR: {str(e)}")
            return {
                'text': '',
                'confidence': 0.0,
                'word_boxes': [],
                'error': str(e)
            }
    
    def _extract_with_easy_ocr(self, image: np.ndarray, confidence_threshold: float, 
                             languages: Optional[List[str]]) -> Dict[str, Any]:
        """Extract text using EasyOCR"""
        try:
            # Update languages if needed
            lang_list = languages if languages else ['en']
            if hasattr(self.easy_ocr, 'lang_list') and self.easy_ocr.lang_list != lang_list:
                import easyocr
                self.easy_ocr = easyocr.Reader(lang_list, gpu=False)
            
            # Perform OCR
            results = self.easy_ocr.readtext(image)
            
            text_lines = []
            word_boxes = []
            confidences = []
            
            for result in results:
                bbox, text, confidence = result
                
                if confidence >= confidence_threshold:
                    text_lines.append(text)
                    word_boxes.append({
                        'text': text,
                        'bbox': bbox,
                        'confidence': confidence
                    })
                    confidences.append(confidence)
            
            full_text = '\n'.join(text_lines)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            return {
                'text': full_text,
                'confidence': avg_confidence,
                'word_boxes': word_boxes,
                'engine': 'EasyOCR'
            }
            
        except Exception as e:
            logger.error(f"Error with EasyOCR: {str(e)}")
            return {
                'text': '',
                'confidence': 0.0,
                'word_boxes': [],
                'error': str(e)
            }
    
    def _extract_with_tesseract(self, image: np.ndarray, confidence_threshold: float) -> Dict[str, Any]:
        """Extract text using Tesseract as fallback"""
        try:
            import pytesseract
            from PIL import Image
            
            # Convert numpy array to PIL Image
            pil_image = Image.fromarray(image)
            
            # Get detailed data with confidence scores
            data = pytesseract.image_to_data(pil_image, output_type=pytesseract.Output.DICT)
            
            text_lines = []
            word_boxes = []
            confidences = []
            
            for i in range(len(data['text'])):
                confidence = float(data['conf'][i])
                text = data['text'][i].strip()
                
                if text and confidence >= confidence_threshold * 100:  # Tesseract uses 0-100 scale
                    text_lines.append(text)
                    
                    # Create bounding box
                    x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                    bbox = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
                    
                    word_boxes.append({
                        'text': text,
                        'bbox': bbox,
                        'confidence': confidence / 100  # Convert to 0-1 scale
                    })
                    confidences.append(confidence / 100)
            
            full_text = ' '.join(text_lines)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            return {
                'text': full_text,
                'confidence': avg_confidence,
                'word_boxes': word_boxes,
                'engine': 'Tesseract'
            }
            
        except Exception as e:
            logger.error(f"Error with Tesseract: {str(e)}")
            return {
                'text': '',
                'confidence': 0.0,
                'word_boxes': [],
                'error': str(e)
            }
    
    def detect_text_regions(self, image: Any) -> List[Dict[str, Any]]:
        """Detect text regions in the image"""
        try:
            processed_image = self._preprocess_image(image)
            
            if self.paddle_ocr:
                # Use PaddleOCR's detection
                result = self.paddle_ocr.ocr(processed_image, rec=False)  # Detection only
                
                regions = []
                if result and result[0]:
                    for region in result[0]:
                        if region:
                            bbox = region
                            regions.append({
                                'bbox': bbox,
                                'type': 'text_region'
                            })
                
                return regions
            
            else:
                # Simple text region detection using OpenCV
                return self._detect_regions_opencv(processed_image)
                
        except Exception as e:
            logger.error(f"Error detecting text regions: {str(e)}")
            return []
    
    def _detect_regions_opencv(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Detect text regions using OpenCV as fallback"""
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Text detection using MSER
            mser = cv2.MSER_create()
            regions, _ = mser.detectRegions(gray)
            
            text_regions = []
            for region in regions:
                x, y, w, h = cv2.boundingRect(region.reshape(-1, 1, 2))
                
                # Filter regions by size
                if w > 20 and h > 10 and w < image.shape[1] * 0.8 and h < image.shape[0] * 0.8:
                    bbox = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
                    text_regions.append({
                        'bbox': bbox,
                        'type': 'text_region'
                    })
            
            return text_regions
            
        except Exception as e:
            logger.error(f"Error in OpenCV text detection: {str(e)}")
            return []
