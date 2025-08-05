import logging
from typing import List, Tuple, Any, Optional
import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter
import io

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ImageProcessor:
    """Advanced image processing utilities for document analysis"""
    
    def __init__(self):
        self.initialized = True
        logger.info("Image processor initialized successfully")
    
    def enhance_image(self, image: Any, enhancement_level: str = 'medium') -> np.ndarray:
        """
        Enhance image quality for better OCR results
        
        Args:
            image: Input image (PIL Image, numpy array, or file path)
            enhancement_level: 'light', 'medium', or 'heavy'
            
        Returns:
            Enhanced image as numpy array
        """
        try:
            # Convert to numpy array
            img_array = self._convert_to_numpy(image)
            
            if img_array is None:
                raise ValueError("Could not convert image to numpy array")
            
            # Apply enhancements based on level
            if enhancement_level == 'light':
                enhanced = self._light_enhancement(img_array)
            elif enhancement_level == 'heavy':
                enhanced = self._heavy_enhancement(img_array)
            else:  # medium
                enhanced = self._medium_enhancement(img_array)
            
            logger.info(f"Image enhanced with {enhancement_level} level")
            return enhanced
            
        except Exception as e:
            logger.error(f"Error enhancing image: {str(e)}")
            # Return original image if enhancement fails
            return self._convert_to_numpy(image)
    
    def _convert_to_numpy(self, image: Any) -> Optional[np.ndarray]:
        """Convert various image formats to numpy array"""
        try:
            if isinstance(image, str):
                # File path
                img = cv2.imread(image)
                if img is not None:
                    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                else:
                    # Try PIL
                    pil_img = Image.open(image)
                    return np.array(pil_img.convert('RGB'))
            
            elif isinstance(image, Image.Image):
                # PIL Image
                return np.array(image.convert('RGB'))
            
            elif isinstance(image, np.ndarray):
                # Already numpy array
                if len(image.shape) == 3 and image.shape[2] == 3:
                    return image
                elif len(image.shape) == 2:
                    # Grayscale, convert to RGB
                    return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
                else:
                    return image
            
            else:
                logger.error(f"Unsupported image type: {type(image)}")
                return None
                
        except Exception as e:
            logger.error(f"Error converting image: {str(e)}")
            return None
    
    def _light_enhancement(self, image: np.ndarray) -> np.ndarray:
        """Light enhancement for good quality images"""
        try:
            # Convert to grayscale for processing
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            # Light noise reduction
            denoised = cv2.medianBlur(gray, 3)
            
            # Slight contrast enhancement
            enhanced = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8)).apply(denoised)
            
            # Convert back to RGB
            if len(image.shape) == 3:
                return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2RGB)
            else:
                return enhanced
                
        except Exception as e:
            logger.error(f"Error in light enhancement: {str(e)}")
            return image
    
    def _medium_enhancement(self, image: np.ndarray) -> np.ndarray:
        """Medium enhancement for average quality images"""
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            # Noise reduction
            denoised = cv2.bilateralFilter(gray, 9, 75, 75)
            
            # Contrast enhancement
            enhanced = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(denoised)
            
            # Sharpening
            kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
            sharpened = cv2.filter2D(enhanced, -1, kernel)
            
            # Convert back to RGB
            if len(image.shape) == 3:
                return cv2.cvtColor(sharpened, cv2.COLOR_GRAY2RGB)
            else:
                return sharpened
                
        except Exception as e:
            logger.error(f"Error in medium enhancement: {str(e)}")
            return image
    
    def _heavy_enhancement(self, image: np.ndarray) -> np.ndarray:
        """Heavy enhancement for poor quality images"""
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            # Aggressive noise reduction
            denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
            
            # Strong contrast enhancement
            enhanced = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(denoised)
            
            # Morphological operations to clean up text
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
            cleaned = cv2.morphologyEx(enhanced, cv2.MORPH_CLOSE, kernel)
            
            # Aggressive sharpening
            kernel = np.array([[-1, -1, -1], [-1, 12, -1], [-1, -1, -1]])
            sharpened = cv2.filter2D(cleaned, -1, kernel)
            
            # Convert back to RGB
            if len(image.shape) == 3:
                return cv2.cvtColor(sharpened, cv2.COLOR_GRAY2RGB)
            else:
                return sharpened
                
        except Exception as e:
            logger.error(f"Error in heavy enhancement: {str(e)}")
            return image
    
    def correct_skew(self, image: np.ndarray, max_angle: float = 45.0) -> np.ndarray:
        """
        Detect and correct skew in document images
        
        Args:
            image: Input image as numpy array
            max_angle: Maximum angle to consider for correction
            
        Returns:
            Skew-corrected image
        """
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            # Detect skew angle
            angle = self._detect_skew_angle(gray, max_angle)
            
            if abs(angle) > 0.5:  # Only correct if angle is significant
                corrected = self._rotate_image(image, angle)
                logger.info(f"Corrected skew by {angle:.2f} degrees")
                return corrected
            else:
                return image
                
        except Exception as e:
            logger.error(f"Error correcting skew: {str(e)}")
            return image
    
    def _detect_skew_angle(self, gray: np.ndarray, max_angle: float) -> float:
        """Detect skew angle using Hough transform"""
        try:
            # Edge detection
            edges = cv2.Canny(gray, 50, 150, apertureSize=3)
            
            # Hough line transform
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
            
            if lines is None:
                return 0.0
            
            # Calculate angles
            angles = []
            for rho, theta in lines[:, 0]:
                angle = np.degrees(theta) - 90
                if abs(angle) <= max_angle:
                    angles.append(angle)
            
            if not angles:
                return 0.0
            
            # Find most common angle
            angle_hist, bins = np.histogram(angles, bins=60, range=(-max_angle, max_angle))
            most_common_angle = bins[np.argmax(angle_hist)]
            
            return most_common_angle
            
        except Exception:
            return 0.0
    
    def _rotate_image(self, image: np.ndarray, angle: float) -> np.ndarray:
        """Rotate image by given angle"""
        try:
            height, width = image.shape[:2]
            center = (width // 2, height // 2)
            
            # Get rotation matrix
            rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            
            # Calculate new dimensions
            cos_angle = abs(rotation_matrix[0, 0])
            sin_angle = abs(rotation_matrix[0, 1])
            new_width = int((height * sin_angle) + (width * cos_angle))
            new_height = int((height * cos_angle) + (width * sin_angle))
            
            # Adjust rotation matrix for new center
            rotation_matrix[0, 2] += (new_width / 2) - center[0]
            rotation_matrix[1, 2] += (new_height / 2) - center[1]
            
            # Perform rotation
            rotated = cv2.warpAffine(image, rotation_matrix, (new_width, new_height), 
                                   flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            
            return rotated
            
        except Exception as e:
            logger.error(f"Error rotating image: {str(e)}")
            return image
    
    def extract_region(self, image: np.ndarray, bbox: List[List[float]]) -> np.ndarray:
        """
        Extract a region from image based on bounding box
        
        Args:
            image: Source image
            bbox: Bounding box coordinates [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
            
        Returns:
            Extracted region as numpy array
        """
        try:
            if not bbox or len(bbox) < 4:
                return image
            
            # Extract coordinates
            x_coords = [point[0] for point in bbox]
            y_coords = [point[1] for point in bbox]
            
            x_min, x_max = int(min(x_coords)), int(max(x_coords))
            y_min, y_max = int(min(y_coords)), int(max(y_coords))
            
            # Ensure coordinates are within image bounds
            height, width = image.shape[:2]
            x_min = max(0, min(x_min, width - 1))
            x_max = max(x_min + 1, min(x_max, width))
            y_min = max(0, min(y_min, height - 1))
            y_max = max(y_min + 1, min(y_max, height))
            
            # Extract region
            region = image[y_min:y_max, x_min:x_max]
            
            return region
            
        except Exception as e:
            logger.error(f"Error extracting region: {str(e)}")
            return image
    
    def resize_image(self, image: np.ndarray, target_size: Optional[Tuple[int, int]] = None, 
                    scale_factor: Optional[float] = None, maintain_aspect: bool = True) -> np.ndarray:
        """
        Resize image with various options
        
        Args:
            image: Input image
            target_size: Target (width, height) tuple
            scale_factor: Scale factor for resizing
            maintain_aspect: Whether to maintain aspect ratio
            
        Returns:
            Resized image
        """
        try:
            height, width = image.shape[:2]
            
            if target_size:
                target_width, target_height = target_size
                
                if maintain_aspect:
                    # Calculate scale factor to fit within target size
                    scale_w = target_width / width
                    scale_h = target_height / height
                    scale = min(scale_w, scale_h)
                    
                    new_width = int(width * scale)
                    new_height = int(height * scale)
                else:
                    new_width, new_height = target_width, target_height
                    
            elif scale_factor:
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
            else:
                return image
            
            # Perform resize
            resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
            
            logger.info(f"Resized image from {width}x{height} to {new_width}x{new_height}")
            return resized
            
        except Exception as e:
            logger.error(f"Error resizing image: {str(e)}")
            return image
    
    def convert_to_binary(self, image: np.ndarray, method: str = 'adaptive') -> np.ndarray:
        """
        Convert image to binary (black and white)
        
        Args:
            image: Input image
            method: 'adaptive', 'otsu', or 'simple'
            
        Returns:
            Binary image
        """
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            if method == 'adaptive':
                # Adaptive thresholding
                binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                             cv2.THRESH_BINARY, 11, 2)
            elif method == 'otsu':
                # Otsu's thresholding
                _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            else:  # simple
                # Simple thresholding
                _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
            
            logger.info(f"Converted to binary using {method} method")
            return binary
            
        except Exception as e:
            logger.error(f"Error converting to binary: {str(e)}")
            return image
    
    def remove_noise(self, image: np.ndarray, noise_type: str = 'mixed') -> np.ndarray:
        """
        Remove various types of noise from image
        
        Args:
            image: Input image
            noise_type: 'salt_pepper', 'gaussian', 'mixed'
            
        Returns:
            Denoised image
        """
        try:
            if noise_type == 'salt_pepper':
                # Median filter for salt and pepper noise
                denoised = cv2.medianBlur(image, 5)
            elif noise_type == 'gaussian':
                # Gaussian blur for gaussian noise
                denoised = cv2.GaussianBlur(image, (5, 5), 0)
            else:  # mixed
                # Bilateral filter for mixed noise
                if len(image.shape) == 3:
                    denoised = cv2.bilateralFilter(image, 9, 75, 75)
                else:
                    # For grayscale
                    denoised = cv2.bilateralFilter(image, 9, 75, 75)
            
            logger.info(f"Removed {noise_type} noise")
            return denoised
            
        except Exception as e:
            logger.error(f"Error removing noise: {str(e)}")
            return image
    
    def enhance_contrast(self, image: np.ndarray, method: str = 'clahe') -> np.ndarray:
        """
        Enhance image contrast
        
        Args:
            image: Input image
            method: 'clahe', 'histogram_eq', or 'gamma'
            
        Returns:
            Contrast-enhanced image
        """
        try:
            if len(image.shape) == 3:
                # Convert to LAB color space for better contrast enhancement
                lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
                l_channel = lab[:, :, 0]
            else:
                l_channel = image.copy()
            
            if method == 'clahe':
                # Contrast Limited Adaptive Histogram Equalization
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                enhanced_l = clahe.apply(l_channel)
            elif method == 'histogram_eq':
                # Regular histogram equalization
                enhanced_l = cv2.equalizeHist(l_channel)
            else:  # gamma
                # Gamma correction
                gamma = 1.2
                enhanced_l = np.power(l_channel / 255.0, 1.0 / gamma) * 255
                enhanced_l = enhanced_l.astype(np.uint8)
            
            if len(image.shape) == 3:
                # Merge back to RGB
                lab[:, :, 0] = enhanced_l
                enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
            else:
                enhanced = enhanced_l
            
            logger.info(f"Enhanced contrast using {method} method")
            return enhanced
            
        except Exception as e:
            logger.error(f"Error enhancing contrast: {str(e)}")
            return image
    
    def detect_text_regions(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect potential text regions in image
        
        Args:
            image: Input image
            
        Returns:
            List of bounding boxes (x, y, width, height)
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image.copy()
            
            # Use MSER for text detection
            mser = cv2.MSER_create(
                _min_area=100,
                _max_area=gray.shape[0] * gray.shape[1] // 4
            )
            
            regions, _ = mser.detectRegions(gray)
            
            text_boxes = []
            for region in regions:
                x, y, w, h = cv2.boundingRect(region.reshape(-1, 1, 2))
                
                # Filter by size and aspect ratio
                if (w > 10 and h > 10 and 
                    w < gray.shape[1] * 0.9 and h < gray.shape[0] * 0.9):
                    text_boxes.append((x, y, w, h))
            
            logger.info(f"Detected {len(text_boxes)} potential text regions")
            return text_boxes
            
        except Exception as e:
            logger.error(f"Error detecting text regions: {str(e)}")
            return []
    
    def create_thumbnail(self, image: np.ndarray, size: Tuple[int, int] = (200, 200)) -> np.ndarray:
        """Create a thumbnail of the image"""
        try:
            return self.resize_image(image, target_size=size, maintain_aspect=True)
        except Exception as e:
            logger.error(f"Error creating thumbnail: {str(e)}")
            return image
    
    def get_image_statistics(self, image: np.ndarray) -> dict:
        """Get statistical information about the image"""
        try:
            stats = {
                'shape': image.shape,
                'dtype': str(image.dtype),
                'size': image.size,
                'min_value': int(np.min(image)),
                'max_value': int(np.max(image)),
                'mean_value': float(np.mean(image)),
                'std_value': float(np.std(image))
            }
            
            if len(image.shape) == 3:
                stats['channels'] = image.shape[2]
                stats['is_grayscale'] = False
            else:
                stats['channels'] = 1
                stats['is_grayscale'] = True
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting image statistics: {str(e)}")
            return {'error': str(e)}
