import logging
from typing import List, Any, Optional
import tempfile
import os
from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
import io

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FileHandler:
    """Handle various document file formats and conversions"""
    
    def __init__(self):
        self.supported_formats = {
            '.pdf': self.pdf_to_images,
            '.docx': self.docx_to_images,
            '.doc': self.docx_to_images,
            '.pptx': self.pptx_to_images,
            '.ppt': self.pptx_to_images,
            '.jpg': self.load_image,
            '.jpeg': self.load_image,
            '.png': self.load_image,
            '.bmp': self.load_image,
            '.tiff': self.load_image,
            '.tif': self.load_image
        }
        logger.info("File handler initialized successfully")
    
    def is_supported_format(self, file_path: str) -> bool:
        """Check if file format is supported"""
        try:
            file_ext = Path(file_path).suffix.lower()
            return file_ext in self.supported_formats
        except Exception:
            return False
    
    def get_file_type(self, file_path: str) -> str:
        """Get file type from extension"""
        try:
            return Path(file_path).suffix.lower()
        except Exception:
            return 'unknown'
    
    def pdf_to_images(self, pdf_path: str, dpi: int = 200) -> List[Image.Image]:
        """
        Convert PDF pages to images using PyMuPDF
        
        Args:
            pdf_path: Path to PDF file
            dpi: Resolution for image conversion
            
        Returns:
            List of PIL Images, one per page
        """
        try:
            images = []
            
            # Open PDF document
            pdf_document = fitz.open(pdf_path)
            
            for page_num in range(len(pdf_document)):
                try:
                    # Get page
                    page = pdf_document[page_num]
                    
                    # Create transformation matrix for DPI
                    mat = fitz.Matrix(dpi / 72.0, dpi / 72.0)
                    
                    # Render page to image
                    pix = page.get_pixmap(matrix=mat)
                    
                    # Convert to PIL Image
                    img_data = pix.tobytes("ppm")
                    img = Image.open(io.BytesIO(img_data))
                    
                    images.append(img)
                    logger.info(f"Converted PDF page {page_num + 1} to image")
                    
                except Exception as e:
                    logger.error(f"Error converting PDF page {page_num + 1}: {str(e)}")
                    # Create a blank image as placeholder
                    blank_img = Image.new('RGB', (800, 600), color='white')
                    images.append(blank_img)
            
            pdf_document.close()
            
            if not images:
                # If no pages were converted, create a placeholder
                logger.warning("No PDF pages converted, creating placeholder")
                blank_img = Image.new('RGB', (800, 600), color='white')
                images.append(blank_img)
            
            return images
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
            # Return a single blank image as fallback
            blank_img = Image.new('RGB', (800, 600), color='white')
            return [blank_img]
    
    def docx_to_images(self, docx_path: str) -> List[Image.Image]:
        """
        Convert DOCX document to images
        
        Args:
            docx_path: Path to DOCX file
            
        Returns:
            List of PIL Images
        """
        try:
            # Try text extraction fallback since docx2pdf isn't available
            return self._docx_to_text_image(docx_path)
                
        except Exception as e:
            logger.error(f"Error processing DOCX {docx_path}: {str(e)}")
            return self._create_error_image(f"Error processing DOCX: {str(e)}")
    
    def _docx_to_text_image(self, docx_path: str) -> List[Image.Image]:
        """Fallback method to extract text from DOCX and create text images"""
        try:
            from docx import Document
            from PIL import Image, ImageDraw, ImageFont
            
            # Load DOCX document
            doc = Document(docx_path)
            
            # Extract text
            full_text = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    full_text.append(paragraph.text)
            
            # Create image with text
            if full_text:
                text_content = '\n\n'.join(full_text)
                return [self._create_text_image(text_content)]
            else:
                return [self._create_error_image("No text content found in DOCX")]
                
        except ImportError:
            logger.error("python-docx not available")
            return [self._create_error_image("DOCX processing not available")]
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {str(e)}")
            return [self._create_error_image(f"DOCX text extraction failed: {str(e)}")]
    
    def pptx_to_images(self, pptx_path: str) -> List[Image.Image]:
        """
        Convert PPTX presentation to images
        
        Args:
            pptx_path: Path to PPTX file
            
        Returns:
            List of PIL Images, one per slide
        """
        try:
            try:
                from pptx import Presentation
                
                # Load presentation
                prs = Presentation(pptx_path)
                
                images = []
                
                for slide_num, slide in enumerate(prs.slides):
                    try:
                        # Extract text from slide
                        slide_text = []
                        for shape in slide.shapes:
                            if hasattr(shape, "text") and shape.text.strip():
                                slide_text.append(shape.text)
                        
                        # Create image with slide content
                        if slide_text:
                            text_content = f"Slide {slide_num + 1}\n\n" + '\n\n'.join(slide_text)
                            slide_image = self._create_text_image(text_content, slide_number=slide_num + 1)
                        else:
                            slide_image = self._create_text_image(f"Slide {slide_num + 1}\n\n[No text content]", slide_number=slide_num + 1)
                        
                        images.append(slide_image)
                        logger.info(f"Processed PPTX slide {slide_num + 1}")
                        
                    except Exception as e:
                        logger.error(f"Error processing slide {slide_num + 1}: {str(e)}")
                        # Create error slide
                        error_image = self._create_error_image(f"Error processing slide {slide_num + 1}")
                        images.append(error_image)
                
                if not images:
                    return [self._create_error_image("No slides found in PPTX")]
                
                return images
                
            except ImportError:
                logger.error("python-pptx not available")
                return [self._create_error_image("PPTX processing not available")]
                
        except Exception as e:
            logger.error(f"Error processing PPTX {pptx_path}: {str(e)}")
            return [self._create_error_image(f"PPTX processing failed: {str(e)}")]
    
    def load_image(self, image_path: str) -> List[Image.Image]:
        """
        Load a single image file
        
        Args:
            image_path: Path to image file
            
        Returns:
            List containing single PIL Image
        """
        try:
            # Load image
            image = Image.open(image_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            logger.info(f"Loaded image: {image_path} ({image.size})")
            return [image]
            
        except Exception as e:
            logger.error(f"Error loading image {image_path}: {str(e)}")
            return [self._create_error_image(f"Error loading image: {str(e)}")]
    
    def _create_text_image(self, text: str, width: int = 800, height: int = 600, 
                          slide_number: Optional[int] = None) -> Image.Image:
        """Create an image with text content"""
        try:
            from PIL import ImageDraw, ImageFont
            
            # Create image
            img = Image.new('RGB', (width, height), color='white')
            draw = ImageDraw.Draw(img)
            
            # Try to use a system font
            try:
                # Try different font sizes
                font_size = 16
                font = ImageFont.truetype("arial.ttf", font_size)
            except (OSError, IOError):
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", font_size)
                except (OSError, IOError):
                    try:
                        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
                    except (OSError, IOError):
                        font = ImageFont.load_default()
            
            # Text wrapping
            margin = 40
            max_width = width - 2 * margin
            
            # Split text into lines that fit
            words = text.split()
            lines = []
            current_line = []
            
            for word in words:
                test_line = ' '.join(current_line + [word])
                bbox = draw.textbbox((0, 0), test_line, font=font)
                line_width = bbox[2] - bbox[0]
                
                if line_width <= max_width:
                    current_line.append(word)
                else:
                    if current_line:
                        lines.append(' '.join(current_line))
                        current_line = [word]
                    else:
                        # Word is too long, split it
                        lines.append(word)
            
            if current_line:
                lines.append(' '.join(current_line))
            
            # Draw text
            y_offset = margin
            line_height = 24
            
            for line in lines:
                if y_offset + line_height > height - margin:
                    # Add "..." if text is too long
                    draw.text((margin, y_offset), "...", fill='black', font=font)
                    break
                
                draw.text((margin, y_offset), line, fill='black', font=font)
                y_offset += line_height
            
            # Add slide number if provided
            if slide_number:
                footer_text = f"Slide {slide_number}"
                draw.text((width - 100, height - 30), footer_text, fill='gray', font=font)
            
            return img
            
        except Exception as e:
            logger.error(f"Error creating text image: {str(e)}")
            # Return a simple error image
            img = Image.new('RGB', (width, height), color='white')
            return img
    
    def _create_error_image(self, error_message: str, width: int = 800, height: int = 600) -> List[Image.Image]:
        """Create an error image with message"""
        try:
            from PIL import ImageDraw, ImageFont
            
            img = Image.new('RGB', (width, height), color='#ffebee')
            draw = ImageDraw.Draw(img)
            
            # Try to get a font
            try:
                font = ImageFont.truetype("arial.ttf", 20)
                small_font = ImageFont.truetype("arial.ttf", 14)
            except (OSError, IOError):
                font = ImageFont.load_default()
                small_font = ImageFont.load_default()
            
            # Draw error message
            draw.text((50, height//2 - 40), "⚠️ Processing Error", fill='#d32f2f', font=font)
            draw.text((50, height//2), error_message, fill='#666', font=small_font)
            
            return [img]
            
        except Exception:
            # Last resort: create a simple colored image
            img = Image.new('RGB', (width, height), color='#ffcdd2')
            return [img]
    
    def extract_metadata(self, file_path: str) -> dict:
        """Extract metadata from various file formats"""
        try:
            file_ext = Path(file_path).suffix.lower()
            file_size = os.path.getsize(file_path)
            
            metadata = {
                'filename': Path(file_path).name,
                'file_extension': file_ext,
                'file_size': file_size,
                'file_size_mb': round(file_size / (1024 * 1024), 2)
            }
            
            # Format-specific metadata
            if file_ext == '.pdf':
                metadata.update(self._extract_pdf_metadata(file_path))
            elif file_ext in ['.docx', '.doc']:
                metadata.update(self._extract_docx_metadata(file_path))
            elif file_ext in ['.pptx', '.ppt']:
                metadata.update(self._extract_pptx_metadata(file_path))
            elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']:
                metadata.update(self._extract_image_metadata(file_path))
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error extracting metadata from {file_path}: {str(e)}")
            return {
                'filename': Path(file_path).name,
                'error': str(e)
            }
    
    def _extract_pdf_metadata(self, pdf_path: str) -> dict:
        """Extract PDF-specific metadata"""
        try:
            pdf_document = fitz.open(pdf_path)
            metadata = pdf_document.metadata
            
            pdf_info = {
                'page_count': len(pdf_document),
                'title': metadata.get('title', ''),
                'author': metadata.get('author', ''),
                'subject': metadata.get('subject', ''),
                'creator': metadata.get('creator', ''),
                'producer': metadata.get('producer', ''),
                'creation_date': metadata.get('creationDate', ''),
                'modification_date': metadata.get('modDate', '')
            }
            
            pdf_document.close()
            return pdf_info
            
        except Exception as e:
            logger.error(f"Error extracting PDF metadata: {str(e)}")
            return {'pdf_error': str(e)}
    
    def _extract_docx_metadata(self, docx_path: str) -> dict:
        """Extract DOCX-specific metadata"""
        try:
            from docx import Document
            
            doc = Document(docx_path)
            props = doc.core_properties
            
            return {
                'title': props.title or '',
                'author': props.author or '',
                'subject': props.subject or '',
                'created': props.created.isoformat() if props.created else '',
                'modified': props.modified.isoformat() if props.modified else '',
                'last_modified_by': props.last_modified_by or '',
                'paragraph_count': len(doc.paragraphs)
            }
            
        except ImportError:
            return {'docx_error': 'python-docx not available'}
        except Exception as e:
            logger.error(f"Error extracting DOCX metadata: {str(e)}")
            return {'docx_error': str(e)}
    
    def _extract_pptx_metadata(self, pptx_path: str) -> dict:
        """Extract PPTX-specific metadata"""
        try:
            from pptx import Presentation
            
            prs = Presentation(pptx_path)
            props = prs.core_properties
            
            return {
                'title': props.title or '',
                'author': props.author or '',
                'subject': props.subject or '',
                'created': props.created.isoformat() if props.created else '',
                'modified': props.modified.isoformat() if props.modified else '',
                'last_modified_by': props.last_modified_by or '',
                'slide_count': len(prs.slides)
            }
            
        except ImportError:
            return {'pptx_error': 'python-pptx not available'}
        except Exception as e:
            logger.error(f"Error extracting PPTX metadata: {str(e)}")
            return {'pptx_error': str(e)}
    
    def _extract_image_metadata(self, image_path: str) -> dict:
        """Extract image-specific metadata"""
        try:
            from PIL import Image
            from PIL.ExifTags import TAGS
            
            with Image.open(image_path) as img:
                metadata = {
                    'width': img.width,
                    'height': img.height,
                    'mode': img.mode,
                    'format': img.format
                }
                
                # Extract EXIF data if available
                if hasattr(img, '_getexif'):
                    exif = img._getexif()
                    if exif:
                        exif_data = {}
                        for tag_id, value in exif.items():
                            tag = TAGS.get(tag_id, tag_id)
                            exif_data[tag] = value
                        metadata['exif'] = exif_data
                
                return metadata
                
        except Exception as e:
            logger.error(f"Error extracting image metadata: {str(e)}")
            return {'image_error': str(e)}
    
    def validate_file(self, file_path: str) -> dict:
        """Validate file and return status information"""
        try:
            if not os.path.exists(file_path):
                return {'valid': False, 'error': 'File does not exist'}
            
            if not os.path.isfile(file_path):
                return {'valid': False, 'error': 'Path is not a file'}
            
            file_size = os.path.getsize(file_path)
            if file_size == 0:
                return {'valid': False, 'error': 'File is empty'}
            
            file_ext = Path(file_path).suffix.lower()
            if not self.is_supported_format(file_path):
                return {'valid': False, 'error': f'Unsupported file format: {file_ext}'}
            
            # Try to open and validate the file
            try:
                if file_ext == '.pdf':
                    doc = fitz.open(file_path)
                    if len(doc) == 0:
                        return {'valid': False, 'error': 'PDF has no pages'}
                    doc.close()
                
                elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']:
                    with Image.open(file_path) as img:
                        img.verify()
                
                # For other formats, basic existence check is sufficient
                
            except Exception as e:
                return {'valid': False, 'error': f'File validation failed: {str(e)}'}
            
            return {
                'valid': True,
                'file_size': file_size,
                'file_type': file_ext,
                'message': 'File is valid and ready for processing'
            }
            
        except Exception as e:
            return {'valid': False, 'error': f'Validation error: {str(e)}'}
