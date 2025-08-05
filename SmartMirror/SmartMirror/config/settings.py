"""
Configuration settings for DocuVerse AI document processing platform
"""

import os
from pathlib import Path

# Application Information
APP_NAME = "DocuVerse AI"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Next-Generation AI Document Processing Platform"

# File Processing Settings
SUPPORTED_FORMATS = {
    '.pdf': 'Portable Document Format',
    '.docx': 'Microsoft Word Document',
    '.doc': 'Microsoft Word Document (Legacy)',
    '.pptx': 'Microsoft PowerPoint Presentation',
    '.ppt': 'Microsoft PowerPoint Presentation (Legacy)',
    '.jpg': 'JPEG Image',
    '.jpeg': 'JPEG Image',
    '.png': 'Portable Network Graphics',
    '.bmp': 'Bitmap Image',
    '.tiff': 'Tagged Image File Format',
    '.tif': 'Tagged Image File Format'
}

# File size limits (in MB)
MAX_FILE_SIZE = 50
MAX_TOTAL_SIZE = 200
MAX_FILES_PER_BATCH = 10

# OCR Settings
OCR_SETTINGS = {
    'default_confidence_threshold': 0.7,
    'supported_languages': [
        'en', 'es', 'fr', 'de', 'it', 'pt', 'nl', 'sv', 'no', 'da', 'fi', 'et', 'lv', 'lt',
        'pl', 'cs', 'sk', 'hu', 'ro', 'hr', 'sl', 'mt', 'sq', 'eu', 'ca', 'gl', 'cy', 'ga',
        'is', 'tr', 'az', 'uz', 'tk', 'ky', 'ar', 'fa', 'ur', 'ps', 'zh', 'ja', 'ko', 'hi',
        'bn', 'gu', 'pa', 'ta', 'te', 'kn', 'ml', 'or', 'as', 'mr', 'ne', 'th', 'el', 'ru',
        'uk', 'bg', 'sr', 'mk', 'be', 'mn', 'kk', 'he', 'yi', 'hy', 'ka'
    ],
    'default_dpi': 200,
    'min_dpi': 150,
    'max_dpi': 600,
    'gpu_acceleration': False  # Set to True if GPU is available and configured
}

# Language Detection Settings
LANGUAGE_DETECTION = {
    'confidence_threshold': 0.1,
    'max_languages_per_document': 5,
    'supported_scripts': [
        'latin', 'arabic', 'chinese', 'japanese', 'korean', 'hindi', 'thai',
        'greek', 'cyrillic', 'hebrew', 'armenian', 'georgian'
    ]
}

# Layout Analysis Settings
LAYOUT_ANALYSIS = {
    'confidence_threshold': 0.5,
    'min_region_size': 100,
    'max_region_overlap': 0.3,
    'reading_order_algorithm': 'top_to_bottom_left_to_right'
}

# Content Classification Settings
CONTENT_CLASSIFICATION = {
    'heading_confidence_threshold': 0.6,
    'table_confidence_threshold': 0.5,
    'image_confidence_threshold': 0.4,
    'paragraph_min_length': 10,
    'list_item_min_count': 2
}

# Text Cleaning Settings
TEXT_CLEANING = {
    'default_level': 'medium',  # 'light', 'medium', 'aggressive'
    'preserve_formatting': True,
    'fix_encoding_issues': True,
    'remove_redundant_content': True,
    'normalize_whitespace': True,
    'apply_ocr_corrections': True
}

# Image Processing Settings
IMAGE_PROCESSING = {
    'default_enhancement_level': 'medium',  # 'light', 'medium', 'heavy'
    'auto_skew_correction': True,
    'max_skew_angle': 45.0,
    'noise_reduction': True,
    'contrast_enhancement': True,
    'resize_large_images': True,
    'max_image_dimension': 4000,
    'thumbnail_size': (200, 200)
}

# Output Generation Settings
OUTPUT_SETTINGS = {
    'generate_markdown': True,
    'generate_json': True,
    'generate_html': True,
    'include_confidence_scores': True,
    'include_bounding_boxes': True,
    'include_language_info': True,
    'preserve_original_formatting': True,
    'generate_summary': False,  # Set to True to enable AI summarization
    'max_summary_length': 500
}

# Performance Settings
PERFORMANCE = {
    'max_workers': min(4, os.cpu_count() or 1),
    'chunk_size': 1000,
    'memory_limit_mb': 1024,
    'timeout_seconds': 300,
    'enable_caching': True,
    'cache_size_mb': 100
}

# Logging Settings
LOGGING = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file_logging': False,
    'log_file_path': 'logs/docuverse.log',
    'max_log_size_mb': 10,
    'backup_count': 5
}

# UI Settings
UI_SETTINGS = {
    'theme': 'light',
    'show_progress_bars': True,
    'show_confidence_scores': True,
    'show_language_tags': True,
    'max_preview_length': 2000,
    'results_per_page': 10,
    'enable_analytics': True
}

# Security Settings
SECURITY = {
    'max_upload_size_mb': MAX_FILE_SIZE,
    'allowed_extensions': list(SUPPORTED_FORMATS.keys()),
    'scan_uploads': False,  # Set to True to enable virus scanning
    'sanitize_filenames': True,
    'temp_file_cleanup': True,
    'temp_file_expiry_hours': 24
}

# API Settings (for future expansion)
API_SETTINGS = {
    'enable_api': False,
    'api_version': 'v1',
    'rate_limiting': True,
    'max_requests_per_minute': 60,
    'require_authentication': True,
    'cors_enabled': True
}

# Database Settings (for future expansion)
DATABASE = {
    'enable_database': False,
    'database_type': 'sqlite',
    'connection_string': 'sqlite:///docuverse.db',
    'pool_size': 5,
    'max_overflow': 10,
    'pool_timeout': 30
}

# External Services (if needed)
EXTERNAL_SERVICES = {
    'translation_service': {
        'enabled': False,
        'provider': 'google',
        'api_key': os.getenv('TRANSLATION_API_KEY', ''),
        'max_text_length': 5000
    },
    'text_to_speech': {
        'enabled': False,
        'provider': 'azure',
        'api_key': os.getenv('TTS_API_KEY', ''),
        'default_voice': 'en-US-AriaNeural'
    },
    'cloud_storage': {
        'enabled': False,
        'provider': 'aws_s3',
        'bucket_name': os.getenv('S3_BUCKET_NAME', ''),
        'access_key': os.getenv('AWS_ACCESS_KEY_ID', ''),
        'secret_key': os.getenv('AWS_SECRET_ACCESS_KEY', ''),
        'region': os.getenv('AWS_REGION', 'us-east-1')
    }
}

# Temporary Directory Settings
TEMP_SETTINGS = {
    'temp_dir': os.getenv('TEMP_DIR', '/tmp/docuverse'),
    'create_temp_dir': True,
    'cleanup_on_startup': True,
    'max_temp_size_gb': 2
}

# Feature Flags
FEATURES = {
    'batch_processing': True,
    'multi_language_support': True,
    'advanced_layout_analysis': True,
    'table_extraction': True,
    'image_analysis': True,
    'handwriting_recognition': False,  # Set to True when TrOCR is implemented
    'form_field_detection': True,
    'signature_detection': False,  # Future feature
    'chart_data_extraction': True,
    'accessibility_features': True,
    'export_formats': ['markdown', 'json', 'html'],
    'real_time_processing': True,
    'progress_tracking': True
}

# Quality Assurance Settings
QA_SETTINGS = {
    'min_confidence_for_auto_accept': 0.85,
    'manual_review_threshold': 0.5,
    'quality_metrics': ['confidence', 'language_consistency', 'layout_accuracy'],
    'enable_quality_reports': True,
    'flag_low_quality_results': True
}

# Accessibility Settings
ACCESSIBILITY = {
    'generate_alt_text': True,
    'reading_order_preservation': True,
    'heading_hierarchy_validation': True,
    'color_contrast_checking': False,
    'screen_reader_compatibility': True,
    'keyboard_navigation': True
}

# Development Settings
DEVELOPMENT = {
    'debug_mode': os.getenv('DEBUG', 'False').lower() == 'true',
    'enable_profiling': False,
    'mock_ocr_for_testing': False,
    'sample_data_generation': False,
    'performance_monitoring': True,
    'error_reporting': True
}

# Validation Functions
def validate_settings():
    """Validate configuration settings"""
    errors = []
    
    # Validate file size limits
    if MAX_FILE_SIZE <= 0:
        errors.append("MAX_FILE_SIZE must be positive")
    
    if MAX_TOTAL_SIZE < MAX_FILE_SIZE:
        errors.append("MAX_TOTAL_SIZE must be >= MAX_FILE_SIZE")
    
    # Validate OCR settings
    if OCR_SETTINGS['default_confidence_threshold'] < 0 or OCR_SETTINGS['default_confidence_threshold'] > 1:
        errors.append("OCR confidence threshold must be between 0 and 1")
    
    # Validate performance settings
    if PERFORMANCE['max_workers'] <= 0:
        errors.append("max_workers must be positive")
    
    # Create temp directory if needed
    if TEMP_SETTINGS['create_temp_dir']:
        temp_dir = Path(TEMP_SETTINGS['temp_dir'])
        try:
            temp_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            errors.append(f"Could not create temp directory: {e}")
    
    if errors:
        raise ValueError("Configuration validation failed: " + "; ".join(errors))
    
    return True

# Initialize settings validation
try:
    validate_settings()
except Exception as e:
    print(f"Configuration warning: {e}")

# Export commonly used settings
__all__ = [
    'APP_NAME', 'APP_VERSION', 'SUPPORTED_FORMATS', 'MAX_FILE_SIZE',
    'OCR_SETTINGS', 'LANGUAGE_DETECTION', 'LAYOUT_ANALYSIS',
    'CONTENT_CLASSIFICATION', 'TEXT_CLEANING', 'IMAGE_PROCESSING',
    'OUTPUT_SETTINGS', 'PERFORMANCE', 'UI_SETTINGS', 'FEATURES'
]
