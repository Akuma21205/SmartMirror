import logging
from typing import Dict, List, Any, Optional
import json
import re
from datetime import datetime
import html

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OutputGenerator:
    """Generate various output formats from processed document content"""
    
    def __init__(self):
        self.initialized = True
        logger.info("Output generator initialized successfully")
    
    def generate_markdown(self, content_blocks: List[Dict[str, Any]], 
                         preserve_formatting: bool = True) -> str:
        """
        Generate clean Markdown from content blocks
        
        Args:
            content_blocks: List of processed content blocks
            preserve_formatting: Whether to preserve original formatting
            
        Returns:
            Formatted Markdown string
        """
        try:
            if not content_blocks:
                return "# Document Processing Results\n\n*No content extracted from the document.*\n"
            
            markdown_lines = []
            markdown_lines.append("# Document Processing Results\n")
            
            # Group blocks by page if multi-page document
            pages = {}
            for block in content_blocks:
                page_num = block.get('page_number', 0)
                if page_num not in pages:
                    pages[page_num] = []
                pages[page_num].append(block)
            
            # Process each page
            for page_num in sorted(pages.keys()):
                page_blocks = pages[page_num]
                
                if len(pages) > 1:
                    markdown_lines.append(f"## Page {page_num + 1}\n")
                
                # Sort blocks by reading order
                sorted_blocks = sorted(page_blocks, key=lambda x: x.get('reading_order', 0))
                
                for block in sorted_blocks:
                    markdown_content = self._convert_block_to_markdown(block, preserve_formatting)
                    if markdown_content:
                        markdown_lines.append(markdown_content)
                        markdown_lines.append("")  # Add spacing between blocks
            
            # Add metadata section
            markdown_lines.append("---")
            markdown_lines.append("## Document Metadata\n")
            
            # Extract summary statistics
            stats = self._calculate_content_statistics(content_blocks)
            for key, value in stats.items():
                markdown_lines.append(f"- **{key.replace('_', ' ').title()}**: {value}")
            
            markdown_lines.append(f"\n*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
            
            return "\n".join(markdown_lines)
            
        except Exception as e:
            logger.error(f"Error generating Markdown: {str(e)}")
            return f"# Error Generating Markdown\n\nAn error occurred: {str(e)}\n"
    
    def _convert_block_to_markdown(self, block: Dict[str, Any], preserve_formatting: bool) -> str:
        """Convert a single content block to Markdown"""
        try:
            block_type = block.get('type', 'paragraph')
            text = block.get('text', '').strip()
            
            if not text:
                return ""
            
            # Clean text for Markdown
            cleaned_text = self._clean_text_for_markdown(text)
            
            if block_type == 'heading':
                return f"## {cleaned_text}\n"
            
            elif block_type == 'subheading':
                return f"### {cleaned_text}\n"
            
            elif block_type == 'paragraph':
                # Handle multi-line paragraphs
                if preserve_formatting and '\n' in cleaned_text:
                    return cleaned_text + "\n"
                else:
                    # Join lines for better readability
                    joined_text = ' '.join(line.strip() for line in cleaned_text.split('\n') if line.strip())
                    return joined_text + "\n"
            
            elif block_type == 'list':
                return self._format_list_markdown(cleaned_text)
            
            elif block_type == 'table':
                return self._format_table_markdown(block)
            
            elif block_type in ['image', 'figure', 'chart']:
                return self._format_image_markdown(block)
            
            elif block_type == 'caption':
                return f"*{cleaned_text}*\n"
            
            elif block_type == 'citation':
                return f"> {cleaned_text}\n"
            
            elif block_type == 'form':
                return f"```\n{cleaned_text}\n```\n"
            
            else:
                # Default paragraph formatting
                return cleaned_text + "\n"
                
        except Exception as e:
            logger.error(f"Error converting block to Markdown: {str(e)}")
            return f"*[Error processing content block: {str(e)}]*\n"
    
    def _clean_text_for_markdown(self, text: str) -> str:
        """Clean text for Markdown output"""
        try:
            # Remove excessive whitespace
            cleaned = re.sub(r'\s+', ' ', text.strip())
            
            # Escape Markdown special characters
            markdown_chars = ['*', '_', '`', '[', ']', '(', ')', '#', '+', '-', '.', '!', '\\']
            for char in markdown_chars:
                if char in cleaned and not self._is_intentional_markdown(cleaned, char):
                    cleaned = cleaned.replace(char, f'\\{char}')
            
            return cleaned
            
        except Exception:
            return text
    
    def _is_intentional_markdown(self, text: str, char: str) -> bool:
        """Check if markdown character is intentionally used for formatting"""
        # Simple heuristic - could be improved
        if char == '*' and text.count('*') == 2:
            return True  # Likely bold/italic formatting
        if char == '_' and text.count('_') == 2:
            return True  # Likely bold/italic formatting
        return False
    
    def _format_list_markdown(self, text: str) -> str:
        """Format list items for Markdown"""
        try:
            lines = text.split('\n')
            formatted_lines = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Remove existing list markers and add consistent ones
                line = re.sub(r'^\s*[•·‣⁃\-\*\+]\s*', '', line)
                line = re.sub(r'^\s*\d+[\.\)]\s*', '', line)
                line = re.sub(r'^\s*[a-zA-Z][\.\)]\s*', '', line)
                
                formatted_lines.append(f"- {line}")
            
            return '\n'.join(formatted_lines) + "\n"
            
        except Exception:
            return f"- {text}\n"
    
    def _format_table_markdown(self, block: Dict[str, Any]) -> str:
        """Format table data as Markdown table"""
        try:
            table_data = block.get('table_data', {})
            
            if not table_data or 'rows' not in table_data:
                # Fallback to text representation
                return f"```\n{block.get('text', '')}\n```\n"
            
            rows = table_data['rows']
            if not rows:
                return f"```\n{block.get('text', '')}\n```\n"
            
            # Build Markdown table
            markdown_lines = []
            
            # Header row
            if table_data.get('headers') and len(table_data['headers']) > 0:
                headers = [str(h).strip() for h in table_data['headers']]
                markdown_lines.append('| ' + ' | '.join(headers) + ' |')
                markdown_lines.append('|' + '---|' * len(headers))
                start_row = 1  # Skip first row as it's used for headers
            else:
                # Use first row as headers
                first_row = [str(cell).strip() for cell in rows[0]] if rows else []
                if first_row:
                    markdown_lines.append('| ' + ' | '.join(first_row) + ' |')
                    markdown_lines.append('|' + '---|' * len(first_row))
                start_row = 1
            
            # Data rows
            for row in rows[start_row:]:
                if row:
                    cells = [str(cell).strip() for cell in row]
                    markdown_lines.append('| ' + ' | '.join(cells) + ' |')
            
            return '\n'.join(markdown_lines) + "\n\n"
            
        except Exception as e:
            logger.error(f"Error formatting table: {str(e)}")
            return f"```\n{block.get('text', '')}\n```\n"
    
    def _format_image_markdown(self, block: Dict[str, Any]) -> str:
        """Format image/figure reference for Markdown"""
        try:
            image_analysis = block.get('image_analysis', {})
            alt_text = image_analysis.get('alt_text', 'Image content detected')
            description = image_analysis.get('description', '')
            
            # Create image placeholder with description
            markdown = f"![{alt_text}](image_placeholder)\n\n"
            
            if description:
                markdown += f"*{description}*\n\n"
            
            # Add dimensions if available
            if 'width' in image_analysis and 'height' in image_analysis:
                markdown += f"*Dimensions: {image_analysis['width']} x {image_analysis['height']} pixels*\n\n"
            
            return markdown
            
        except Exception:
            return "![Image](image_placeholder)\n\n"
    
    def generate_json(self, content_blocks: List[Dict[str, Any]], 
                     include_confidence: bool = True, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generate structured JSON output
        
        Args:
            content_blocks: List of processed content blocks
            include_confidence: Whether to include confidence scores
            metadata: Additional metadata to include
            
        Returns:
            Structured JSON dictionary
        """
        try:
            json_output = {
                "document_info": {
                    "processing_timestamp": datetime.now().isoformat(),
                    "total_blocks": len(content_blocks),
                    "content_statistics": self._calculate_content_statistics(content_blocks)
                },
                "content_blocks": [],
                "metadata": metadata or {}
            }
            
            # Process each content block
            for i, block in enumerate(content_blocks):
                json_block = {
                    "block_id": block.get('id', f"block_{i}"),
                    "type": block.get('type', 'unknown'),
                    "subtype": block.get('subtype'),
                    "page_number": block.get('page_number', 0),
                    "reading_order": block.get('reading_order', i),
                    "text": block.get('text', ''),
                    "bounding_box": block.get('bbox', []),
                    "languages": block.get('languages', []),
                    "primary_language": block.get('primary_language', 'unknown')
                }
                
                # Add confidence scores if requested
                if include_confidence:
                    json_block["confidence"] = block.get('confidence', 0.0)
                
                # Add type-specific data
                if block.get('type') == 'table' and 'table_data' in block:
                    json_block["table_data"] = block['table_data']
                
                if block.get('type') in ['image', 'figure', 'chart'] and 'image_analysis' in block:
                    json_block["image_analysis"] = block['image_analysis']
                
                # Add metadata
                if 'metadata' in block:
                    json_block["formatting"] = block['metadata']
                
                json_output["content_blocks"].append(json_block)
            
            # Add summary statistics
            json_output["summary"] = {
                "languages_detected": list(set(
                    lang for block in content_blocks 
                    for lang in block.get('languages', [])
                )),
                "content_types": self._get_content_type_distribution(content_blocks),
                "total_text_length": sum(len(block.get('text', '')) for block in content_blocks),
                "page_count": len(set(block.get('page_number', 0) for block in content_blocks))
            }
            
            return json_output
            
        except Exception as e:
            logger.error(f"Error generating JSON: {str(e)}")
            return {
                "error": str(e),
                "document_info": {
                    "processing_timestamp": datetime.now().isoformat(),
                    "total_blocks": 0
                },
                "content_blocks": [],
                "metadata": {}
            }
    
    def generate_html(self, content_blocks: List[Dict[str, Any]], 
                     title: str = "Document Processing Results") -> str:
        """
        Generate HTML output with styling
        
        Args:
            content_blocks: List of processed content blocks
            title: HTML document title
            
        Returns:
            Complete HTML document string
        """
        try:
            html_parts = []
            
            # HTML header
            html_parts.append(self._generate_html_header(title))
            
            # Document content
            html_parts.append('<div class="document-content">')
            
            if not content_blocks:
                html_parts.append('<p class="no-content">No content extracted from the document.</p>')
            else:
                # Group by pages
                pages = {}
                for block in content_blocks:
                    page_num = block.get('page_number', 0)
                    if page_num not in pages:
                        pages[page_num] = []
                    pages[page_num].append(block)
                
                # Render each page
                for page_num in sorted(pages.keys()):
                    page_blocks = pages[page_num]
                    
                    if len(pages) > 1:
                        html_parts.append(f'<div class="page-section" id="page-{page_num}">')
                        html_parts.append(f'<h2 class="page-title">Page {page_num + 1}</h2>')
                    
                    # Sort blocks by reading order
                    sorted_blocks = sorted(page_blocks, key=lambda x: x.get('reading_order', 0))
                    
                    for block in sorted_blocks:
                        html_content = self._convert_block_to_html(block)
                        if html_content:
                            html_parts.append(html_content)
                    
                    if len(pages) > 1:
                        html_parts.append('</div>')
            
            html_parts.append('</div>')
            
            # Add metadata section
            html_parts.append(self._generate_html_metadata(content_blocks))
            
            # HTML footer
            html_parts.append(self._generate_html_footer())
            
            return '\n'.join(html_parts)
            
        except Exception as e:
            logger.error(f"Error generating HTML: {str(e)}")
            return f"""
            <!DOCTYPE html>
            <html>
            <head><title>Error</title></head>
            <body>
                <h1>Error Generating HTML</h1>
                <p>An error occurred: {html.escape(str(e))}</p>
            </body>
            </html>
            """
    
    def _generate_html_header(self, title: str) -> str:
        """Generate HTML header with CSS styling"""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
            color: #333;
        }}
        
        .document-content {{
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        
        .page-section {{
            margin-bottom: 40px;
            border-bottom: 2px solid #e9ecef;
            padding-bottom: 20px;
        }}
        
        .page-title {{
            color: #495057;
            border-bottom: 1px solid #dee2e6;
            padding-bottom: 10px;
        }}
        
        .content-block {{
            margin-bottom: 20px;
            padding: 15px;
            border-left: 3px solid #007bff;
            background: #f8f9fa;
            border-radius: 5px;
        }}
        
        .heading {{
            font-size: 1.5em;
            font-weight: bold;
            color: #212529;
            margin-bottom: 15px;
        }}
        
        .subheading {{
            font-size: 1.3em;
            font-weight: bold;
            color: #495057;
            margin-bottom: 12px;
        }}
        
        .paragraph {{
            text-align: justify;
            margin-bottom: 15px;
        }}
        
        .table-container {{
            overflow-x: auto;
            margin: 20px 0;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
        }}
        
        th, td {{
            border: 1px solid #dee2e6;
            padding: 12px;
            text-align: left;
        }}
        
        th {{
            background-color: #e9ecef;
            font-weight: bold;
        }}
        
        .list-item {{
            margin-bottom: 8px;
            padding-left: 20px;
        }}
        
        .image-placeholder {{
            background: #e9ecef;
            border: 2px dashed #adb5bd;
            padding: 40px;
            text-align: center;
            margin: 20px 0;
            border-radius: 5px;
        }}
        
        .metadata {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin-top: 20px;
        }}
        
        .metadata h3 {{
            color: #495057;
            margin-bottom: 15px;
        }}
        
        .metadata-item {{
            margin-bottom: 8px;
        }}
        
        .confidence-score {{
            display: inline-block;
            background: #28a745;
            color: white;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 0.8em;
        }}
        
        .low-confidence {{
            background: #ffc107;
            color: #212529;
        }}
        
        .very-low-confidence {{
            background: #dc3545;
        }}
        
        .language-tag {{
            display: inline-block;
            background: #17a2b8;
            color: white;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 0.75em;
            margin: 2px;
        }}
    </style>
</head>
<body>
    <h1>{html.escape(title)}</h1>"""
    
    def _convert_block_to_html(self, block: Dict[str, Any]) -> str:
        """Convert a content block to HTML"""
        try:
            block_type = block.get('type', 'paragraph')
            text = block.get('text', '').strip()
            confidence = block.get('confidence', 0.0)
            languages = block.get('languages', [])
            
            if not text and block_type not in ['image', 'figure', 'chart']:
                return ""
            
            # Escape HTML
            escaped_text = html.escape(text)
            
            # Build HTML based on type
            html_content = f'<div class="content-block {block_type}">'
            
            # Add confidence and language indicators
            if confidence > 0:
                confidence_class = 'confidence-score'
                if confidence < 0.5:
                    confidence_class += ' very-low-confidence'
                elif confidence < 0.7:
                    confidence_class += ' low-confidence'
                
                html_content += f'<span class="{confidence_class}">{confidence:.1%}</span> '
            
            if languages:
                for lang in languages:
                    html_content += f'<span class="language-tag">{lang}</span> '
            
            # Content based on type
            if block_type == 'heading':
                html_content += f'<div class="heading">{escaped_text}</div>'
            
            elif block_type == 'subheading':
                html_content += f'<div class="subheading">{escaped_text}</div>'
            
            elif block_type == 'paragraph':
                paragraphs = escaped_text.split('\n\n')
                for para in paragraphs:
                    if para.strip():
                        html_content += f'<div class="paragraph">{para.strip()}</div>'
            
            elif block_type == 'list':
                html_content += '<ul>'
                lines = escaped_text.split('\n')
                for line in lines:
                    line = line.strip()
                    if line:
                        # Remove list markers
                        line = re.sub(r'^\s*[•·‣⁃\-\*\+]\s*', '', line)
                        line = re.sub(r'^\s*\d+[\.\)]\s*', '', line)
                        html_content += f'<li class="list-item">{line}</li>'
                html_content += '</ul>'
            
            elif block_type == 'table':
                html_content += self._format_table_html(block)
            
            elif block_type in ['image', 'figure', 'chart']:
                html_content += self._format_image_html(block)
            
            elif block_type == 'caption':
                html_content += f'<div class="caption"><em>{escaped_text}</em></div>'
            
            else:
                html_content += f'<div class="paragraph">{escaped_text}</div>'
            
            html_content += '</div>'
            return html_content
            
        except Exception as e:
            logger.error(f"Error converting block to HTML: {str(e)}")
            return f'<div class="content-block error">Error processing content block: {html.escape(str(e))}</div>'
    
    def _format_table_html(self, block: Dict[str, Any]) -> str:
        """Format table data as HTML table"""
        try:
            table_data = block.get('table_data', {})
            
            if not table_data or 'rows' not in table_data:
                return f'<pre>{html.escape(block.get("text", ""))}</pre>'
            
            rows = table_data['rows']
            if not rows:
                return f'<pre>{html.escape(block.get("text", ""))}</pre>'
            
            html_content = '<div class="table-container"><table>'
            
            # Headers
            if table_data.get('headers'):
                html_content += '<thead><tr>'
                for header in table_data['headers']:
                    html_content += f'<th>{html.escape(str(header))}</th>'
                html_content += '</tr></thead>'
                start_row = 1
            else:
                # Use first row as headers
                html_content += '<thead><tr>'
                for cell in rows[0] if rows else []:
                    html_content += f'<th>{html.escape(str(cell))}</th>'
                html_content += '</tr></thead>'
                start_row = 1
            
            # Data rows
            html_content += '<tbody>'
            for row in rows[start_row:]:
                html_content += '<tr>'
                for cell in row:
                    html_content += f'<td>{html.escape(str(cell))}</td>'
                html_content += '</tr>'
            html_content += '</tbody></table></div>'
            
            return html_content
            
        except Exception:
            return f'<pre>{html.escape(block.get("text", ""))}</pre>'
    
    def _format_image_html(self, block: Dict[str, Any]) -> str:
        """Format image placeholder for HTML"""
        try:
            image_analysis = block.get('image_analysis', {})
            alt_text = image_analysis.get('alt_text', 'Image content detected')
            description = image_analysis.get('description', 'Image or chart detected in document')
            
            html_content = f'''
            <div class="image-placeholder">
                <strong>📊 {html.escape(alt_text)}</strong><br>
                <em>{html.escape(description)}</em>
            '''
            
            if 'width' in image_analysis and 'height' in image_analysis:
                html_content += f'<br><small>Dimensions: {image_analysis["width"]} x {image_analysis["height"]} pixels</small>'
            
            html_content += '</div>'
            return html_content
            
        except Exception:
            return '<div class="image-placeholder"><strong>📊 Image Content</strong></div>'
    
    def _generate_html_metadata(self, content_blocks: List[Dict[str, Any]]) -> str:
        """Generate HTML metadata section"""
        try:
            stats = self._calculate_content_statistics(content_blocks)
            
            html_content = '''
            <div class="metadata">
                <h3>📊 Document Analysis</h3>
            '''
            
            for key, value in stats.items():
                html_content += f'<div class="metadata-item"><strong>{key.replace("_", " ").title()}:</strong> {value}</div>'
            
            html_content += f'''
                <div class="metadata-item">
                    <strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </div>
            </div>
            '''
            
            return html_content
            
        except Exception:
            return '<div class="metadata"><h3>Metadata</h3><p>Error generating metadata</p></div>'
    
    def _generate_html_footer(self) -> str:
        """Generate HTML footer"""
        return """
</body>
</html>
"""
    
    def generate_summary(self, content_blocks: List[Dict[str, Any]]) -> str:
        """
        Generate AI-powered summary of the document content
        
        Args:
            content_blocks: List of processed content blocks
            
        Returns:
            Generated summary text
        """
        try:
            if not content_blocks:
                return "No content available for summarization."
            
            # Extract all text content
            all_text = []
            headings = []
            tables_count = 0
            images_count = 0
            
            for block in content_blocks:
                text = block.get('text', '').strip()
                block_type = block.get('type', 'paragraph')
                
                if text:
                    if block_type in ['heading', 'subheading']:
                        headings.append(text)
                    elif block_type == 'paragraph':
                        all_text.append(text)
                    elif block_type == 'table':
                        tables_count += 1
                    elif block_type in ['image', 'figure', 'chart']:
                        images_count += 1
            
            # Generate summary based on content
            summary_parts = []
            
            # Document structure summary
            summary_parts.append(f"This document contains {len(content_blocks)} content blocks across {len(set(block.get('page_number', 0) for block in content_blocks))} page(s).")
            
            # Content type summary
            if headings:
                summary_parts.append(f"The document is structured with {len(headings)} main sections: {', '.join(headings[:3])}{'...' if len(headings) > 3 else ''}.")
            
            if tables_count > 0:
                summary_parts.append(f"It includes {tables_count} table(s) with structured data.")
            
            if images_count > 0:
                summary_parts.append(f"There are {images_count} visual element(s) such as images, charts, or figures.")
            
            # Text content summary
            full_text = ' '.join(all_text)
            if full_text:
                word_count = len(full_text.split())
                summary_parts.append(f"The main text content consists of approximately {word_count} words.")
                
                # Simple extractive summary (first few sentences)
                sentences = re.split(r'[.!?]+', full_text)
                key_sentences = [s.strip() for s in sentences[:3] if s.strip() and len(s.strip()) > 20]
                
                if key_sentences:
                    summary_parts.append("Key content includes: " + ' '.join(key_sentences) + "...")
            
            # Language information
            languages = set()
            for block in content_blocks:
                languages.update(block.get('languages', []))
            
            if languages:
                lang_list = ', '.join(sorted(languages))
                summary_parts.append(f"The document contains content in the following language(s): {lang_list}.")
            
            return ' '.join(summary_parts)
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return f"Summary generation failed: {str(e)}"
    
    def _calculate_content_statistics(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate content statistics"""
        try:
            stats = {
                'total_blocks': len(content_blocks),
                'total_pages': len(set(block.get('page_number', 0) for block in content_blocks)),
                'content_types': {},
                'languages_detected': [],
                'total_words': 0,
                'average_confidence': 0.0
            }
            
            confidences = []
            all_languages = set()
            
            for block in content_blocks:
                # Count content types
                block_type = block.get('type', 'unknown')
                stats['content_types'][block_type] = stats['content_types'].get(block_type, 0) + 1
                
                # Collect languages
                all_languages.update(block.get('languages', []))
                
                # Count words
                text = block.get('text', '')
                stats['total_words'] += len(text.split())
                
                # Collect confidence scores
                confidence = block.get('confidence', 0.0)
                if confidence > 0:
                    confidences.append(confidence)
            
            stats['languages_detected'] = sorted(list(all_languages))
            
            if confidences:
                stats['average_confidence'] = f"{sum(confidences) / len(confidences):.1%}"
            else:
                stats['average_confidence'] = "N/A"
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating statistics: {str(e)}")
            return {'error': str(e)}
    
    def _get_content_type_distribution(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, int]:
        """Get distribution of content types"""
        distribution = {}
        for block in content_blocks:
            block_type = block.get('type', 'unknown')
            distribution[block_type] = distribution.get(block_type, 0) + 1
        return distribution
