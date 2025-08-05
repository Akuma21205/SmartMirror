"""
Smart extraction features for advanced document processing
"""
import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import json

logger = logging.getLogger(__name__)

class SmartExtraction:
    """Advanced smart extraction capabilities"""
    
    def __init__(self):
        # Regex patterns for various entities
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'(\+?\d{1,4}[\s-]?)?(\(?\d{3}\)?[\s-]?)?\d{3}[\s-]?\d{4}',
            'url': r'https?://(?:[-\w.])+(?:\:[0-9]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?',
            'date': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b',
            'time': r'\b\d{1,2}:\d{2}(?::\d{2})?(?:\s?[AaPp][Mm])?\b',
            'currency': r'\$\s?\d{1,3}(?:,?\d{3})*(?:\.\d{2})?|\d{1,3}(?:,?\d{3})*(?:\.\d{2})?\s?(?:USD|EUR|GBP|JPY)',
            'percentage': r'\d+(?:\.\d+)?%',
            'address': r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
            'ip_address': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
            'coordinates': r'[-+]?\d{1,3}\.\d+,\s*[-+]?\d{1,3}\.\d+'
        }
        
        # Form field patterns
        self.form_patterns = {
            'name': r'(?i)(?:first|last|full)\s*name|name:',
            'address': r'(?i)address|street|city|state|zip|postal',
            'contact': r'(?i)phone|email|contact|telephone|mobile',
            'date_field': r'(?i)date|born|birth|dob',
            'signature': r'(?i)signature|sign|initial',
            'checkbox': r'(?i)\[\s*\]|\☐|\☑|\✓|check'
        }
        
        # Document type indicators
        self.document_types = {
            'invoice': ['invoice', 'bill', 'payment', 'due', 'amount', 'total'],
            'contract': ['agreement', 'contract', 'terms', 'conditions', 'party'],
            'resume': ['experience', 'education', 'skills', 'objective', 'cv'],
            'medical': ['patient', 'diagnosis', 'medication', 'doctor', 'medical'],
            'legal': ['court', 'legal', 'law', 'attorney', 'case', 'plaintiff'],
            'academic': ['university', 'college', 'student', 'course', 'grade'],
            'financial': ['bank', 'account', 'balance', 'transaction', 'statement'],
            'government': ['government', 'official', 'department', 'agency', 'public']
        }
    
    def extract_smart_entities(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract smart entities from document content"""
        try:
            all_text = self._extract_all_text(content_blocks)
            
            entities = {}
            for entity_type, pattern in self.patterns.items():
                matches = re.findall(pattern, all_text, re.IGNORECASE)
                if matches:
                    # Clean and deduplicate matches
                    clean_matches = list(set([match.strip() for match in matches if match.strip()]))
                    entities[entity_type] = {
                        'count': len(clean_matches),
                        'values': clean_matches[:10]  # Limit to 10 for display
                    }
            
            return {
                'extracted_entities': entities,
                'total_entities': sum(data['count'] for data in entities.values()),
                'entity_types_found': list(entities.keys())
            }
            
        except Exception as e:
            logger.error(f"Error extracting smart entities: {str(e)}")
            return {
                'extracted_entities': {},
                'total_entities': 0,
                'entity_types_found': [],
                'error': str(e)
            }
    
    def detect_document_type(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect document type based on content analysis"""
        try:
            all_text = self._extract_all_text(content_blocks).lower()
            
            type_scores = {}
            for doc_type, keywords in self.document_types.items():
                score = 0
                for keyword in keywords:
                    score += len(re.findall(r'\b' + keyword + r'\b', all_text))
                type_scores[doc_type] = score
            
            # Determine most likely type
            if type_scores:
                best_type = max(type_scores, key=type_scores.get)
                confidence = min(1.0, type_scores[best_type] / 10)  # Normalize
                
                return {
                    'predicted_type': best_type,
                    'confidence': round(confidence, 2),
                    'type_scores': type_scores,
                    'indicators_found': type_scores[best_type]
                }
            else:
                return {
                    'predicted_type': 'unknown',
                    'confidence': 0.0,
                    'type_scores': {},
                    'indicators_found': 0
                }
                
        except Exception as e:
            logger.error(f"Error detecting document type: {str(e)}")
            return {
                'predicted_type': 'unknown',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def extract_key_value_pairs(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract key-value pairs from structured content"""
        try:
            kv_pairs = []
            
            for block in content_blocks:
                if block.get('type') == 'text' and block.get('text'):
                    text = block['text']
                    
                    # Look for key-value patterns
                    patterns = [
                        r'([A-Za-z\s]+):\s*([^\n]+)',  # Key: Value
                        r'([A-Za-z\s]+)\s*=\s*([^\n]+)',  # Key = Value
                        r'([A-Za-z\s]+)\s*-\s*([^\n]+)',  # Key - Value
                        r'([A-Za-z\s]+)\s*\|\s*([^\n]+)'   # Key | Value
                    ]
                    
                    for pattern in patterns:
                        matches = re.findall(pattern, text)
                        for key, value in matches:
                            key = key.strip()
                            value = value.strip()
                            if len(key) > 1 and len(value) > 1 and len(key) < 50:
                                kv_pairs.append({
                                    'key': key,
                                    'value': value,
                                    'block_index': content_blocks.index(block)
                                })
            
            return {
                'key_value_pairs': kv_pairs,
                'total_pairs': len(kv_pairs),
                'unique_keys': len(set(pair['key'] for pair in kv_pairs))
            }
            
        except Exception as e:
            logger.error(f"Error extracting key-value pairs: {str(e)}")
            return {
                'key_value_pairs': [],
                'total_pairs': 0,
                'unique_keys': 0,
                'error': str(e)
            }
    
    def detect_form_fields(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect form fields in the document"""
        try:
            form_fields = []
            all_text = self._extract_all_text(content_blocks)
            
            for field_type, pattern in self.form_patterns.items():
                matches = re.finditer(pattern, all_text, re.IGNORECASE)
                for match in matches:
                    # Try to find associated value or blank space
                    start_pos = match.start()
                    end_pos = match.end()
                    
                    # Look for text after the field label
                    after_text = all_text[end_pos:end_pos+100]
                    
                    form_fields.append({
                        'field_type': field_type,
                        'label': match.group(),
                        'position': start_pos,
                        'context': after_text.strip()[:50]
                    })
            
            return {
                'form_fields': form_fields,
                'total_fields': len(form_fields),
                'field_types': list(set(field['field_type'] for field in form_fields)),
                'is_form_document': len(form_fields) > 2
            }
            
        except Exception as e:
            logger.error(f"Error detecting form fields: {str(e)}")
            return {
                'form_fields': [],
                'total_fields': 0,
                'field_types': [],
                'is_form_document': False,
                'error': str(e)
            }
    
    def extract_tables_advanced(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Advanced table extraction and analysis"""
        try:
            tables = []
            
            for i, block in enumerate(content_blocks):
                if block.get('type') == 'table':
                    table_data = block.get('data', [])
                    if table_data:
                        # Analyze table structure
                        analysis = self._analyze_table_structure(table_data)
                        
                        tables.append({
                            'table_index': i,
                            'rows': len(table_data),
                            'columns': len(table_data[0]) if table_data else 0,
                            'data': table_data,
                            'analysis': analysis,
                            'extracted_data': self._extract_table_data(table_data)
                        })
                
                # Also look for table-like text patterns
                elif block.get('type') == 'text':
                    text = block.get('text', '')
                    if self._looks_like_table(text):
                        parsed_table = self._parse_text_table(text)
                        if parsed_table:
                            tables.append({
                                'table_index': i,
                                'source': 'text_parsing',
                                'rows': len(parsed_table),
                                'columns': len(parsed_table[0]) if parsed_table else 0,
                                'data': parsed_table,
                                'extracted_data': self._extract_table_data(parsed_table)
                            })
            
            return {
                'tables': tables,
                'total_tables': len(tables),
                'total_cells': sum(t['rows'] * t['columns'] for t in tables),
                'has_financial_data': self._has_financial_data(tables),
                'summary': self._create_table_summary(tables)
            }
            
        except Exception as e:
            logger.error(f"Error in advanced table extraction: {str(e)}")
            return {
                'tables': [],
                'total_tables': 0,
                'total_cells': 0,
                'error': str(e)
            }
    
    def extract_signatures_and_dates(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract signatures and important dates"""
        try:
            signatures = []
            dates = []
            
            for block in content_blocks:
                if block.get('type') == 'text' and block.get('text'):
                    text = block['text']
                    
                    # Look for signature-related text
                    signature_patterns = [
                        r'(?i)signature:?\s*([^\n]+)',
                        r'(?i)signed:?\s*([^\n]+)',
                        r'(?i)by:?\s*([^\n]+)',
                        r'(?i)authorized:?\s*([^\n]+)'
                    ]
                    
                    for pattern in signature_patterns:
                        matches = re.findall(pattern, text)
                        for match in matches:
                            if match.strip():
                                signatures.append({
                                    'text': match.strip(),
                                    'type': 'text_signature',
                                    'block_index': content_blocks.index(block)
                                })
                    
                    # Extract dates with context
                    date_matches = re.finditer(self.patterns['date'], text)
                    for match in date_matches:
                        # Get context around the date
                        start = max(0, match.start() - 20)
                        end = min(len(text), match.end() + 20)
                        context = text[start:end]
                        
                        dates.append({
                            'date': match.group(),
                            'context': context.strip(),
                            'block_index': content_blocks.index(block)
                        })
            
            return {
                'signatures': signatures,
                'dates': dates,
                'signature_count': len(signatures),
                'date_count': len(dates),
                'has_signatures': len(signatures) > 0,
                'has_dates': len(dates) > 0
            }
            
        except Exception as e:
            logger.error(f"Error extracting signatures and dates: {str(e)}")
            return {
                'signatures': [],
                'dates': [],
                'signature_count': 0,
                'date_count': 0,
                'error': str(e)
            }
    
    def analyze_document_security(self, content_blocks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze document for sensitive information"""
        try:
            sensitive_data = {
                'pii_detected': [],
                'financial_info': [],
                'confidential_markers': [],
                'security_level': 'low'
            }
            
            all_text = self._extract_all_text(content_blocks)
            
            # Detect PII
            pii_patterns = {
                'ssn': self.patterns['ssn'],
                'credit_card': self.patterns['credit_card'],
                'email': self.patterns['email'],
                'phone': self.patterns['phone']
            }
            
            for pii_type, pattern in pii_patterns.items():
                matches = re.findall(pattern, all_text)
                if matches:
                    sensitive_data['pii_detected'].append({
                        'type': pii_type,
                        'count': len(matches),
                        'samples': [self._mask_sensitive(match) for match in matches[:3]]
                    })
            
            # Detect financial information
            financial_patterns = [
                r'account\s*number',
                r'routing\s*number',
                r'bank\s*account',
                r'credit\s*score',
                r'salary',
                r'income'
            ]
            
            for pattern in financial_patterns:
                if re.search(pattern, all_text, re.IGNORECASE):
                    sensitive_data['financial_info'].append(pattern)
            
            # Detect confidentiality markers
            confidential_patterns = [
                r'confidential',
                r'private',
                r'restricted',
                r'classified',
                r'internal\s*use',
                r'proprietary'
            ]
            
            for pattern in confidential_patterns:
                matches = re.findall(pattern, all_text, re.IGNORECASE)
                if matches:
                    sensitive_data['confidential_markers'].extend(matches)
            
            # Determine security level
            score = 0
            score += len(sensitive_data['pii_detected']) * 3
            score += len(sensitive_data['financial_info']) * 2
            score += len(sensitive_data['confidential_markers'])
            
            if score >= 10:
                security_level = 'high'
            elif score >= 5:
                security_level = 'medium'
            else:
                security_level = 'low'
            
            sensitive_data['security_level'] = security_level
            sensitive_data['security_score'] = score
            
            return sensitive_data
            
        except Exception as e:
            logger.error(f"Error analyzing document security: {str(e)}")
            return {
                'pii_detected': [],
                'financial_info': [],
                'confidential_markers': [],
                'security_level': 'unknown',
                'error': str(e)
            }
    
    # Helper methods
    def _extract_all_text(self, content_blocks: List[Dict[str, Any]]) -> str:
        """Extract all text from content blocks"""
        text_parts = []
        for block in content_blocks:
            if block.get('type') == 'text' and block.get('text'):
                text_parts.append(block['text'])
        return '\n'.join(text_parts)
    
    def _analyze_table_structure(self, table_data: List[List[str]]) -> Dict[str, Any]:
        """Analyze table structure"""
        if not table_data:
            return {}
        
        analysis = {
            'has_header': False,
            'numeric_columns': [],
            'text_columns': [],
            'empty_cells': 0,
            'column_types': []
        }
        
        # Check if first row looks like header
        if len(table_data) > 1:
            first_row = table_data[0]
            second_row = table_data[1]
            
            # Simple heuristic: if first row has more text and second has numbers
            first_row_numeric = sum(1 for cell in first_row if self._is_numeric(cell))
            second_row_numeric = sum(1 for cell in second_row if self._is_numeric(cell))
            
            analysis['has_header'] = second_row_numeric > first_row_numeric
        
        # Analyze column types
        if table_data:
            num_cols = len(table_data[0])
            for col_idx in range(num_cols):
                column_values = [row[col_idx] if col_idx < len(row) else '' 
                               for row in table_data]
                
                numeric_count = sum(1 for val in column_values if self._is_numeric(val))
                
                if numeric_count > len(column_values) * 0.7:
                    analysis['numeric_columns'].append(col_idx)
                    analysis['column_types'].append('numeric')
                else:
                    analysis['text_columns'].append(col_idx)
                    analysis['column_types'].append('text')
        
        # Count empty cells
        for row in table_data:
            for cell in row:
                if not cell or not cell.strip():
                    analysis['empty_cells'] += 1
        
        return analysis
    
    def _extract_table_data(self, table_data: List[List[str]]) -> Dict[str, Any]:
        """Extract structured data from table"""
        if not table_data:
            return {}
        
        extracted = {
            'totals': [],
            'currencies': [],
            'dates': [],
            'percentages': []
        }
        
        for row in table_data:
            for cell in row:
                if cell:
                    # Look for currency values
                    currency_matches = re.findall(self.patterns['currency'], cell)
                    extracted['currencies'].extend(currency_matches)
                    
                    # Look for percentages
                    percent_matches = re.findall(self.patterns['percentage'], cell)
                    extracted['percentages'].extend(percent_matches)
                    
                    # Look for dates
                    date_matches = re.findall(self.patterns['date'], cell)
                    extracted['dates'].extend(date_matches)
                    
                    # Look for total indicators
                    if re.search(r'(?i)total|sum|subtotal', cell):
                        extracted['totals'].append(cell)
        
        return extracted
    
    def _looks_like_table(self, text: str) -> bool:
        """Check if text looks like a table"""
        lines = text.split('\n')
        if len(lines) < 2:
            return False
        
        # Look for consistent delimiters
        delimiters = ['|', '\t', '  ']
        for delimiter in delimiters:
            consistent_count = 0
            for line in lines:
                if delimiter in line:
                    consistent_count += 1
            
            if consistent_count >= len(lines) * 0.8:  # 80% of lines have delimiter
                return True
        
        return False
    
    def _parse_text_table(self, text: str) -> Optional[List[List[str]]]:
        """Parse text that looks like a table"""
        lines = text.split('\n')
        table_data = []
        
        # Try different delimiters
        delimiters = ['|', '\t']
        
        for delimiter in delimiters:
            if delimiter in text:
                for line in lines:
                    if line.strip():
                        cells = [cell.strip() for cell in line.split(delimiter)]
                        if len(cells) > 1:
                            table_data.append(cells)
                
                if len(table_data) > 1:  # At least 2 rows
                    return table_data
        
        # Try space-based parsing for aligned columns
        if not table_data:
            # This is more complex and would need column detection
            pass
        
        return None
    
    def _has_financial_data(self, tables: List[Dict[str, Any]]) -> bool:
        """Check if tables contain financial data"""
        for table in tables:
            extracted = table.get('extracted_data', {})
            if extracted.get('currencies') or extracted.get('percentages'):
                return True
        return False
    
    def _create_table_summary(self, tables: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create summary of table content"""
        total_currencies = 0
        total_percentages = 0
        total_dates = 0
        
        for table in tables:
            extracted = table.get('extracted_data', {})
            total_currencies += len(extracted.get('currencies', []))
            total_percentages += len(extracted.get('percentages', []))
            total_dates += len(extracted.get('dates', []))
        
        return {
            'financial_values': total_currencies,
            'percentage_values': total_percentages,
            'date_values': total_dates,
            'likely_financial_document': total_currencies > 0,
            'likely_statistical_document': total_percentages > 3
        }
    
    def _is_numeric(self, value: str) -> bool:
        """Check if value is numeric"""
        if not value:
            return False
        
        # Remove common non-numeric characters
        cleaned = re.sub(r'[$,% ]', '', value.strip())
        
        try:
            float(cleaned)
            return True
        except ValueError:
            return False
    
    def _mask_sensitive(self, value: str) -> str:
        """Mask sensitive information for display"""
        if len(value) <= 4:
            return '*' * len(value)
        else:
            return value[:2] + '*' * (len(value) - 4) + value[-2:]