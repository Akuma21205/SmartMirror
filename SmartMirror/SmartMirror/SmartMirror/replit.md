# Overview

DocuVerse AI is a next-generation AI document processing platform that revolutionizes document digitization and understanding. The system can handle multiple document formats (PDF, DOCX, PPT, images) and performs advanced OCR, layout analysis, and content extraction while supporting 100+ languages. It uses a modular architecture with specialized components for OCR processing, layout analysis, language detection, content classification, and output generation to transform documents into structured Markdown and JSON formats.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Streamlit-based Web Interface**: Single-page application built with Streamlit providing file upload capabilities, processing status display, and results visualization
- **Session State Management**: Maintains processing history and statistics across user sessions
- **Responsive Layout**: Wide layout with expandable sidebar for configuration options
- **Real-time Feedback**: Live preview of processing results with progress indicators

## Backend Architecture
- **Document Processing Pipeline**: Orchestrated through `DocumentProcessor` class that coordinates all processing stages
- **Modular Component Design**: Each processing stage is encapsulated in dedicated classes:
  - `OCREngine`: Handles text extraction using PaddleOCR, EasyOCR, and Tesseract fallbacks
  - `LayoutAnalyzer`: Analyzes document structure using LayoutParser with Detectron2 models
  - `LanguageDetector`: Multi-language detection using langdetect and polyglot libraries
  - `ContentClassifier`: Intelligent classification of content blocks (headings, paragraphs, tables, charts)
  - `OutputGenerator`: Converts processed content to Markdown and JSON formats

## Data Processing Flow
1. **File Handling**: Multi-format support with conversion to image arrays for processing
2. **Image Enhancement**: Preprocessing pipeline for OCR optimization
3. **OCR Processing**: Multi-engine approach with confidence scoring
4. **Layout Analysis**: Region detection and spatial relationship mapping
5. **Content Classification**: Element type identification and hierarchy preservation
6. **Output Generation**: Structured format conversion with metadata preservation

## Utility Services
- **File Handler**: Manages document format conversion and validation
- **Image Processor**: Advanced image enhancement and preprocessing
- **Text Cleaner**: OCR error correction and text normalization

## Configuration Management
- Centralized settings in `config/settings.py` with support for:
  - File format definitions and size limits
  - OCR engine parameters and language support
  - Processing thresholds and optimization settings

# External Dependencies

## AI/ML Libraries
- **PaddleOCR**: Primary OCR engine for text extraction
- **EasyOCR**: Secondary OCR engine for fallback scenarios
- **LayoutParser**: Document layout analysis using Detectron2 models
- **Tesseract (pytesseract)**: Tertiary OCR fallback option

## Language Processing
- **langdetect**: Primary language identification library
- **polyglot**: Secondary language detection with extended script support

## Document Processing
- **PyMuPDF (fitz)**: PDF parsing and page-to-image conversion
- **python-docx**: Microsoft Word document processing
- **python-pptx**: PowerPoint presentation handling

## Image Processing
- **OpenCV (cv2)**: Computer vision operations and image preprocessing
- **Pillow (PIL)**: Image manipulation and format conversion
- **NumPy**: Numerical operations for image arrays

## Web Framework
- **Streamlit**: Web application framework for user interface
- **Plotly Express**: Data visualization for processing statistics

## Data Handling
- **Pandas**: Data manipulation for processing statistics
- **JSON**: Structured output format generation
- **pathlib**: Modern file system path handling

## System Requirements
- Python 3.7+ runtime environment
- Optional GPU support for accelerated OCR processing
- File system access for temporary file processing
- Memory allocation for large document processing