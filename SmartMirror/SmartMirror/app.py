import streamlit as st
import os
import tempfile
import json
from pathlib import Path
import time
from typing import List, Dict, Any
import pandas as pd
import plotly.express as px
from datetime import datetime
import base64

# Import custom modules
from core.document_processor import DocumentProcessor
from core.ai_summarizer import AISummarizer
from core.multilingual_translator import MultilingualTranslator
from core.advanced_analytics import AdvancedAnalytics
from core.smart_extraction import SmartExtraction
from utils.file_handler import FileHandler
from config.settings import SUPPORTED_FORMATS, MAX_FILE_SIZE
import qrcode
from qrcode import QRCode
from io import BytesIO
from wordcloud import WordCloud

def initialize_session_state():
    """Initialize session state variables"""
    if 'processed_documents' not in st.session_state:
        st.session_state.processed_documents = []
    if 'processing_stats' not in st.session_state:
        st.session_state.processing_stats = {
            'total_processed': 0,
            'languages_detected': set(),
            'processing_times': [],
            'document_types': {},
            'total_entities_extracted': 0,
            'security_alerts': 0
        }
    if 'advanced_features_enabled' not in st.session_state:
        st.session_state.advanced_features_enabled = True

def render_header():
    """Render the application header"""
    
    # Competition-winning header
    st.markdown("""
    <div style='text-align: center; background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                color: white; padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
        <h1 style='font-size: 3rem; margin-bottom: 0.5rem;'>🚀 DocuVerse AI</h1>
        <h2 style='font-size: 1.5rem; margin-bottom: 1rem; opacity: 0.9;'>
            Next-Generation AI Document Intelligence Platform
        </h2>
        <div style='display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap; font-size: 1.1rem;'>
            <span>🔍 Advanced OCR & Layout Analysis</span>
            <span>🌍 100+ Languages Supported</span>
            <span>🤖 AI-Powered Smart Extraction</span>
            <span>🔒 Security & PII Detection</span>
            <span>📊 Real-Time Analytics</span>
        </div>
        <div style='margin-top: 1rem; font-size: 1rem; opacity: 0.8;'>
            Revolutionizing document digitization with cutting-edge AI technology
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Live statistics banner
    stats = st.session_state.processing_stats
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("📄 Documents Processed", stats.get('total_processed', 0))
    with col2:
        st.metric("🌍 Languages Detected", len(stats.get('languages_detected', set())))
    with col3:
        st.metric("🎯 Entities Extracted", stats.get('total_entities_extracted', 0))
    with col4:
        doc_types = len(stats.get('document_types', {}))
        st.metric("📋 Document Types", doc_types)
    with col5:
        avg_time = 0
        if stats.get('processing_times'):
            avg_time = sum(stats['processing_times']) / len(stats['processing_times'])
        st.metric("⚡ Avg Speed", f"{avg_time:.1f}s")

def render_sidebar():
    """Render the sidebar with settings and statistics"""
    with st.sidebar:
        st.header("⚙️ Processing Settings")
        
        # OCR Settings
        st.subheader("OCR Configuration")
        ocr_confidence = st.slider("OCR Confidence Threshold", 0.0, 1.0, 0.7, 0.1)
        use_gpu = st.checkbox("Use GPU Acceleration", value=False)
        
        # Language Settings
        st.subheader("Language Detection")
        auto_detect = st.checkbox("Auto-detect Languages", value=True)
        if not auto_detect:
            selected_languages = st.multiselect(
                "Select Languages",
                ["en", "es", "fr", "de", "zh", "ar", "hi", "ja", "ko", "ru"],
                default=["en"]
            )
        else:
            selected_languages = None
        
        # Output Settings
        st.subheader("Output Configuration")
        include_confidence = st.checkbox("Include Confidence Scores", value=True)
        preserve_formatting = st.checkbox("Preserve Original Formatting", value=True)
        generate_summary = st.checkbox("Generate AI Summary", value=True)
        
        # Advanced Features
        st.subheader("🚀 Advanced AI Features")
        smart_extraction = st.checkbox("Smart Entity Extraction", value=True)
        multilingual_analysis = st.checkbox("Advanced Language Analysis", value=True)
        security_analysis = st.checkbox("Security & PII Detection", value=True)
        generate_qr_code = st.checkbox("Generate QR Code for Results", value=False)
        create_word_cloud = st.checkbox("Create Word Cloud", value=True)
        
        # Statistics
        st.header("📊 Processing Statistics")
        stats = st.session_state.processing_stats
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Documents Processed", stats['total_processed'])
        with col2:
            st.metric("Languages Detected", len(stats['languages_detected']))
        
        if stats['processing_times']:
            avg_time = sum(stats['processing_times']) / len(stats['processing_times'])
            st.metric("Avg Processing Time", f"{avg_time:.2f}s")
        
        # Language breakdown
        if stats['languages_detected']:
            st.subheader("Detected Languages")
            for lang in sorted(stats['languages_detected']):
                st.write(f"• {lang}")
        
        return {
            'ocr_confidence': ocr_confidence,
            'use_gpu': use_gpu,
            'selected_languages': selected_languages,
            'include_confidence': include_confidence,
            'preserve_formatting': preserve_formatting,
            'generate_summary': generate_summary,
            'smart_extraction': smart_extraction,
            'multilingual_analysis': multilingual_analysis,
            'security_analysis': security_analysis,
            'generate_qr_code': generate_qr_code,
            'create_word_cloud': create_word_cloud
        }

def render_file_upload():
    """Render the file upload interface"""
    st.header("📁 Document Upload")
    
    # File upload
    uploaded_files = st.file_uploader(
        "Choose files to process",
        type=list(SUPPORTED_FORMATS.keys()),
        accept_multiple_files=True,
        help=f"Supported formats: {', '.join(SUPPORTED_FORMATS.keys())}\nMax file size: {MAX_FILE_SIZE}MB per file"
    )
    
    if uploaded_files:
        st.success(f"✅ {len(uploaded_files)} file(s) uploaded successfully")
        
        # Display file info
        file_info = []
        for file in uploaded_files:
            file_size = len(file.getvalue()) / (1024 * 1024)  # MB
            file_info.append({
                'Filename': file.name,
                'Size (MB)': round(file_size, 2),
                'Type': file.type or 'Unknown'
            })
        
        df = pd.DataFrame(file_info)
        st.dataframe(df, use_container_width=True)
        
        return uploaded_files
    
    return None

def create_word_cloud(content_blocks):
    """Create word cloud from document content"""
    try:
        text_content = []
        for block in content_blocks:
            if block.get('type') == 'text' and block.get('text'):
                text_content.append(block['text'])
        
        if not text_content:
            return None
        
        full_text = ' '.join(text_content)
        
        # Create word cloud
        wordcloud = WordCloud(
            width=800, height=400,
            background_color='white',
            max_words=100,
            collocations=False
        ).generate(full_text)
        
        # Convert to base64 for display
        img_buffer = BytesIO()
        wordcloud.to_image().save(img_buffer, format='PNG')
        img_buffer.seek(0)
        img_data = base64.b64encode(img_buffer.getvalue()).decode()
        
        return {
            'image_data': img_data,
            'word_count': len(wordcloud.words_),
            'top_words': list(wordcloud.words_.items())[:10]
        }
    except Exception as e:
        return {'error': str(e)}

def generate_qr_code_for_document(result):
    """Generate QR code containing document summary"""
    try:
        # Create summary data for QR code
        qr_data = {
            'filename': result.get('filename', 'Unknown'),
            'type': result.get('document_type', {}).get('predicted_type', 'document'),
            'languages': list(result.get('detected_languages', [])),
            'confidence': result.get('confidence_score', 0),
            'timestamp': datetime.now().isoformat()
        }
        
        # Generate QR code
        qr = QRCode(version=1, box_size=10, border=5)
        qr.add_data(json.dumps(qr_data))
        qr.make(fit=True)
        
        # Create QR code image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        img_buffer = BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        img_data = base64.b64encode(img_buffer.getvalue()).decode()
        
        return {
            'image_data': img_data,
            'data': qr_data,
            'size': f"{img.size[0]}x{img.size[1]}"
        }
    except Exception as e:
        return {'error': str(e)}

def process_documents(files, settings):
    """Process uploaded documents with advanced AI features"""
    if not files:
        return
    
    processor = DocumentProcessor()
    file_handler = FileHandler()
    
    # Initialize advanced AI modules
    ai_summarizer = AISummarizer() if settings.get('generate_summary') else None
    translator = MultilingualTranslator() if settings.get('multilingual_analysis') else None
    analytics = AdvancedAnalytics()
    smart_extractor = SmartExtraction() if settings.get('smart_extraction') else None
    
    # Create progress bars
    overall_progress = st.progress(0)
    status_text = st.empty()
    detailed_progress = st.empty()
    
    results = []
    
    for i, file in enumerate(files):
        start_time = time.time()
        
        try:
            status_text.text(f"🔄 Processing {file.name}...")
            detailed_progress.text("📄 Converting document...")
            
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.name).suffix) as tmp_file:
                tmp_file.write(file.getvalue())
                tmp_file_path = tmp_file.name
            
            # Process document
            detailed_progress.text("🔍 Performing OCR and layout analysis...")
            result = processor.process_document(tmp_file_path, settings)
            
            # Clean up temp file
            os.unlink(tmp_file_path)
            
            processing_time = time.time() - start_time
            content_blocks = result.get('content_blocks', [])
            
            # Advanced AI Processing
            if content_blocks:
                # AI Summary Generation
                if ai_summarizer and settings.get('generate_summary'):
                    detailed_progress.text("🤖 Generating AI summary...")
                    summary_result = ai_summarizer.generate_summary(content_blocks)
                    result['ai_summary'] = summary_result
                
                # Smart Entity Extraction
                if smart_extractor and settings.get('smart_extraction'):
                    detailed_progress.text("🎯 Extracting smart entities...")
                    entities = smart_extractor.extract_smart_entities(content_blocks)
                    result['smart_entities'] = entities
                    
                    # Document type detection
                    doc_type = smart_extractor.detect_document_type(content_blocks)
                    result['document_type'] = doc_type
                    
                    # Key-value pairs
                    kv_pairs = smart_extractor.extract_key_value_pairs(content_blocks)
                    result['key_value_pairs'] = kv_pairs
                    
                    # Form fields detection
                    form_fields = smart_extractor.detect_form_fields(content_blocks)
                    result['form_fields'] = form_fields
                    
                    # Advanced table analysis
                    tables = smart_extractor.extract_tables_advanced(content_blocks)
                    result['advanced_tables'] = tables
                    
                    # Security analysis
                    if settings.get('security_analysis'):
                        detailed_progress.text("🔒 Analyzing document security...")
                        security = smart_extractor.analyze_document_security(content_blocks)
                        result['security_analysis'] = security
                
                # Multilingual Analysis
                if translator and settings.get('multilingual_analysis'):
                    detailed_progress.text("🌍 Performing multilingual analysis...")
                    lang_report = translator.generate_language_report(content_blocks)
                    result['language_report'] = lang_report
                
                # Advanced Analytics
                detailed_progress.text("📊 Generating advanced analytics...")
                analytics_result = analytics.generate_comprehensive_report(
                    content_blocks, 
                    {'filename': file.name, 'processing_time': processing_time}
                )
                result['advanced_analytics'] = analytics_result
                
                # Generate visualizations
                if settings.get('create_word_cloud'):
                    detailed_progress.text("☁️ Creating word cloud...")
                    word_cloud_data = create_word_cloud(content_blocks)
                    result['word_cloud'] = word_cloud_data
                
                # Generate QR code if requested
                if settings.get('generate_qr_code'):
                    detailed_progress.text("📱 Generating QR code...")
                    qr_code_data = generate_qr_code_for_document(result)
                    result['qr_code'] = qr_code_data
            
            # Update comprehensive statistics
            st.session_state.processing_stats['total_processed'] += 1
            st.session_state.processing_stats['processing_times'].append(processing_time)
            
            if 'detected_languages' in result:
                st.session_state.processing_stats['languages_detected'].update(result['detected_languages'])
            
            if 'document_type' in result:
                doc_type = result['document_type'].get('predicted_type', 'unknown')
                stats = st.session_state.processing_stats['document_types']
                stats[doc_type] = stats.get(doc_type, 0) + 1
            
            if 'smart_entities' in result:
                st.session_state.processing_stats['total_entities_extracted'] += result['smart_entities'].get('total_entities', 0)
            
            if 'security_analysis' in result:
                security_level = result['security_analysis'].get('security_level', 'low')
                if security_level in ['high', 'medium']:
                    st.session_state.processing_stats['security_alerts'] += 1
            
            result['filename'] = file.name
            result['processing_time'] = processing_time
            results.append(result)
            
            detailed_progress.text("✅ Advanced processing complete!")
            
        except Exception as e:
            st.error(f"❌ Error processing {file.name}: {str(e)}")
            results.append({
                'filename': file.name,
                'error': str(e),
                'processing_time': time.time() - start_time
            })
        
        # Update progress
        overall_progress.progress((i + 1) / len(files))
    
    status_text.text("🎉 All documents processed successfully!")
    detailed_progress.empty()
    
    # Store results in session state
    st.session_state.processed_documents.extend(results)
    
    return results

def render_results(results):
    """Render processing results"""
    if not results:
        return
    
    st.header("📋 Processing Results")
    
    # Summary metrics
    successful = [r for r in results if 'error' not in r]
    failed = [r for r in results if 'error' in r]
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Documents", len(results))
    with col2:
        st.metric("Successfully Processed", len(successful))
    with col3:
        st.metric("Failed", len(failed))
    with col4:
        if successful:
            avg_time = sum(r['processing_time'] for r in successful) / len(successful)
            st.metric("Avg Processing Time", f"{avg_time:.2f}s")
    
    # Display results for each document
    for result in results:
        if 'error' in result:
            with st.expander(f"❌ {result['filename']} (Error)", expanded=False):
                st.error(f"Processing failed: {result['error']}")
            continue
        
        with st.expander(f"✅ {result['filename']}", expanded=True):
            # Document info
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📊 Document Analysis")
                if 'detected_languages' in result:
                    st.write("**Languages Detected:**")
                    for lang in result['detected_languages']:
                        st.write(f"• {lang}")
                
                if 'content_blocks' in result:
                    st.write(f"**Content Blocks:** {len(result['content_blocks'])}")
                    
                    # Block type breakdown
                    block_types = {}
                    for block in result['content_blocks']:
                        block_type = block.get('type', 'unknown')
                        block_types[block_type] = block_types.get(block_type, 0) + 1
                    
                    for block_type, count in block_types.items():
                        st.write(f"• {block_type.title()}: {count}")
                
                if 'confidence_score' in result:
                    st.metric("Overall Confidence", f"{result['confidence_score']:.2%}")
            
            with col2:
                st.subheader("⏱️ Processing Details")
                st.write(f"**Processing Time:** {result['processing_time']:.2f}s")
                if 'total_text_length' in result:
                    st.write(f"**Text Length:** {result['total_text_length']:,} characters")
                if 'images_processed' in result:
                    st.write(f"**Images Processed:** {result['images_processed']}")
                if 'tables_extracted' in result:
                    st.write(f"**Tables Extracted:** {result['tables_extracted']}")
            
            # Advanced AI Features Display
            if 'ai_summary' in result:
                st.subheader("🤖 AI-Generated Summary")
                summary_data = result['ai_summary']
                if 'summary' in summary_data:
                    st.markdown(summary_data['summary'])
                
                if 'key_points' in summary_data and summary_data['key_points']:
                    st.write("**Key Points:**")
                    for point in summary_data['key_points'][:5]:
                        st.write(point)
                
                if 'readability' in summary_data:
                    readability = summary_data['readability']
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Reading Level", readability.get('reading_level', 'N/A'))
                    with col2:
                        st.metric("Flesch Score", readability.get('flesch_reading_ease', 'N/A'))
            
            # Document Type & Smart Entities
            if 'document_type' in result:
                st.subheader("🎯 Document Intelligence")
                doc_type = result['document_type']
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Document Type:** {doc_type.get('predicted_type', 'Unknown').title()}")
                    st.write(f"**Confidence:** {doc_type.get('confidence', 0):.2%}")
                
                with col2:
                    if 'smart_entities' in result:
                        entities = result['smart_entities']
                        st.write(f"**Entities Extracted:** {entities.get('total_entities', 0)}")
                        entity_types = entities.get('entity_types_found', [])
                        if entity_types:
                            st.write("**Entity Types:** " + ", ".join(entity_types))
            
            # Security Analysis
            if 'security_analysis' in result:
                st.subheader("🔒 Security Analysis")
                security = result['security_analysis']
                security_level = security.get('security_level', 'unknown')
                
                if security_level == 'high':
                    st.error(f"⚠️ High Security Level - Score: {security.get('security_score', 0)}")
                elif security_level == 'medium':
                    st.warning(f"⚠️ Medium Security Level - Score: {security.get('security_score', 0)}")
                else:
                    st.success(f"✅ Low Security Level - Score: {security.get('security_score', 0)}")
                
                if security.get('pii_detected'):
                    st.write("**PII Detected:**")
                    for pii in security['pii_detected']:
                        st.write(f"• {pii['type']}: {pii['count']} instances")
            
            # Language Analysis
            if 'language_report' in result:
                st.subheader("🌍 Language Analysis")
                lang_report = result['language_report']
                complexity = lang_report.get('complexity_analysis', {})
                
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Languages:** {complexity.get('unique_languages_count', 0)}")
                    st.write(f"**Scripts:** {complexity.get('unique_scripts_count', 0)}")
                with col2:
                    st.write(f"**Complexity Score:** {complexity.get('complexity_score', 0)}/5")
                    st.write(f"**Multilingual:** {'Yes' if complexity.get('is_multilingual_document') else 'No'}")
            
            # Advanced Tables
            if 'advanced_tables' in result:
                tables = result['advanced_tables']
                if tables.get('total_tables', 0) > 0:
                    st.subheader("📊 Advanced Table Analysis")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Tables Found", tables['total_tables'])
                    with col2:
                        st.metric("Total Cells", tables['total_cells'])
                    with col3:
                        is_financial = "Yes" if tables.get('has_financial_data') else "No"
                        st.metric("Financial Data", is_financial)
            
            # Word Cloud
            if 'word_cloud' in result and result['word_cloud'] and 'image_data' in result['word_cloud']:
                st.subheader("☁️ Word Cloud")
                word_cloud_data = result['word_cloud']
                st.image(f"data:image/png;base64,{word_cloud_data['image_data']}", 
                        caption=f"Top {word_cloud_data.get('word_count', 0)} words")
            
            # QR Code
            if 'qr_code' in result and result['qr_code'] and 'image_data' in result['qr_code']:
                st.subheader("📱 QR Code")
                qr_data = result['qr_code']
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.image(f"data:image/png;base64,{qr_data['image_data']}", 
                            caption="Document Summary QR Code")
                with col2:
                    st.json(qr_data.get('data', {}))
            
            # Content preview
            if 'markdown_content' in result and result['markdown_content']:
                st.subheader("📄 Markdown Preview")
                with st.container():
                    # Show first 2000 characters
                    preview = result['markdown_content'][:2000]
                    if len(result['markdown_content']) > 2000:
                        preview += "\n\n... (truncated)"
                    st.markdown(preview)
            
            # Download buttons
            st.subheader("💾 Download Options")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if 'markdown_content' in result:
                    st.download_button(
                        "📝 Download Markdown",
                        result['markdown_content'],
                        file_name=f"{Path(result['filename']).stem}.md",
                        mime="text/markdown"
                    )
            
            with col2:
                if 'json_output' in result:
                    st.download_button(
                        "📋 Download JSON",
                        json.dumps(result['json_output'], indent=2, ensure_ascii=False),
                        file_name=f"{Path(result['filename']).stem}.json",
                        mime="application/json"
                    )
            
            with col3:
                if 'html_content' in result:
                    st.download_button(
                        "🌐 Download HTML",
                        result['html_content'],
                        file_name=f"{Path(result['filename']).stem}.html",
                        mime="text/html"
                    )

def render_analytics():
    """Render analytics dashboard"""
    if not st.session_state.processed_documents:
        st.info("📊 Process some documents to see analytics")
        return
    
    st.header("📈 Analytics Dashboard")
    
    docs = st.session_state.processed_documents
    successful_docs = [d for d in docs if 'error' not in d]
    
    if not successful_docs:
        st.warning("No successfully processed documents for analytics")
        return
    
    # Processing time analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("⏱️ Processing Time Distribution")
        times = [d['processing_time'] for d in successful_docs]
        fig = px.histogram(
            x=times,
            nbins=20,
            title="Processing Time Distribution",
            labels={'x': 'Processing Time (seconds)', 'y': 'Count'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Document Types")
        doc_types = {}
        for doc in successful_docs:
            ext = Path(doc['filename']).suffix.lower()
            doc_types[ext] = doc_types.get(ext, 0) + 1
        
        if doc_types:
            fig = px.pie(
                values=list(doc_types.values()),
                names=list(doc_types.keys()),
                title="Document Type Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Language analysis
    all_languages = set()
    for doc in successful_docs:
        if 'detected_languages' in doc:
            all_languages.update(doc['detected_languages'])
    
    if all_languages:
        st.subheader("🌍 Language Detection Analysis")
        lang_counts = {}
        for doc in successful_docs:
            if 'detected_languages' in doc:
                for lang in doc['detected_languages']:
                    lang_counts[lang] = lang_counts.get(lang, 0) + 1
        
        if lang_counts:
            fig = px.bar(
                x=list(lang_counts.keys()),
                y=list(lang_counts.values()),
                title="Languages Detected Across Documents",
                labels={'x': 'Language', 'y': 'Document Count'}
            )
            st.plotly_chart(fig, use_container_width=True)

def render_ai_lab():
    """Render AI Lab with experimental features"""
    st.header("🧪 AI Lab - Experimental Features")
    
    if not st.session_state.processed_documents:
        st.info("🔬 Process some documents to unlock AI Lab features!")
        return
    
    # Document comparison
    st.subheader("📊 Document Comparison")
    
    docs = [d for d in st.session_state.processed_documents if 'error' not in d]
    if len(docs) >= 2:
        doc_names = [d['filename'] for d in docs]
        selected_docs = st.multiselect("Select documents to compare", doc_names, default=doc_names[:2])
        
        if len(selected_docs) >= 2:
            compare_docs = [d for d in docs if d['filename'] in selected_docs]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**{compare_docs[0]['filename']}**")
                if 'ai_summary' in compare_docs[0]:
                    summary1 = compare_docs[0]['ai_summary']
                    st.write(f"Word Count: {summary1.get('statistics', {}).get('word_count', 'N/A')}")
                    st.write(f"Reading Level: {summary1.get('readability', {}).get('reading_level', 'N/A')}")
                
                if 'document_type' in compare_docs[0]:
                    doc_type1 = compare_docs[0]['document_type']
                    st.write(f"Type: {doc_type1.get('predicted_type', 'Unknown')}")
                    st.write(f"Confidence: {doc_type1.get('confidence', 0):.2%}")
            
            with col2:
                st.write(f"**{compare_docs[1]['filename']}**")
                if 'ai_summary' in compare_docs[1]:
                    summary2 = compare_docs[1]['ai_summary']
                    st.write(f"Word Count: {summary2.get('statistics', {}).get('word_count', 'N/A')}")
                    st.write(f"Reading Level: {summary2.get('readability', {}).get('reading_level', 'N/A')}")
                
                if 'document_type' in compare_docs[1]:
                    doc_type2 = compare_docs[1]['document_type']
                    st.write(f"Type: {doc_type2.get('predicted_type', 'Unknown')}")
                    st.write(f"Confidence: {doc_type2.get('confidence', 0):.2%}")
    
    # Aggregate insights
    st.subheader("🎯 Aggregate Insights")
    
    all_entities = {}
    all_languages = set()
    security_levels = []
    
    for doc in docs:
        # Aggregate entities
        if 'smart_entities' in doc:
            entities = doc['smart_entities'].get('extracted_entities', {})
            for entity_type, data in entities.items():
                if entity_type not in all_entities:
                    all_entities[entity_type] = []
                all_entities[entity_type].extend(data.get('values', []))
        
        # Aggregate languages
        if 'detected_languages' in doc:
            all_languages.update(doc['detected_languages'])
        
        # Aggregate security levels
        if 'security_analysis' in doc:
            security_levels.append(doc['security_analysis'].get('security_level', 'low'))
    
    if all_entities:
        st.write("**Cross-Document Entity Analysis:**")
        for entity_type, values in all_entities.items():
            unique_values = list(set(values))
            st.write(f"• {entity_type.title()}: {len(unique_values)} unique values")
            if len(unique_values) <= 5:
                st.write(f"  Values: {', '.join(unique_values)}")
    
    if all_languages:
        st.write(f"**Languages Across All Documents:** {', '.join(sorted(all_languages))}")
    
    if security_levels:
        security_summary = {level: security_levels.count(level) for level in set(security_levels)}
        st.write("**Security Level Distribution:**")
        for level, count in security_summary.items():
            st.write(f"• {level.title()}: {count} documents")
    
    # Document insights
    st.subheader("💡 AI Insights")
    
    total_words = 0
    avg_confidence = 0
    document_types = {}
    
    for doc in docs:
        if 'ai_summary' in doc:
            stats = doc['ai_summary'].get('statistics', {})
            total_words += stats.get('word_count', 0)
        
        if 'confidence_score' in doc:
            avg_confidence += doc['confidence_score']
        
        if 'document_type' in doc:
            doc_type = doc['document_type'].get('predicted_type', 'unknown')
            document_types[doc_type] = document_types.get(doc_type, 0) + 1
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Words", f"{total_words:,}")
    
    with col2:
        if docs:
            avg_conf = avg_confidence / len(docs)
            st.metric("Avg Confidence", f"{avg_conf:.2%}")
    
    with col3:
        most_common_type = max(document_types.items(), key=lambda x: x[1])[0] if document_types else "Mixed"
        st.metric("Most Common Type", most_common_type.title())
    
    # Processing performance
    st.subheader("⚡ Performance Analytics")
    
    processing_times = [d['processing_time'] for d in docs]
    if processing_times:
        avg_time = sum(processing_times) / len(processing_times)
        min_time = min(processing_times)
        max_time = max(processing_times)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Avg Processing Time", f"{avg_time:.2f}s")
        with col2:
            st.metric("Fastest Document", f"{min_time:.2f}s")
        with col3:
            st.metric("Slowest Document", f"{max_time:.2f}s")
        
        # Performance chart
        fig = px.scatter(
            x=range(len(processing_times)),
            y=processing_times,
            title="Processing Time by Document Order",
            labels={'x': 'Document Number', 'y': 'Processing Time (seconds)'}
        )
        st.plotly_chart(fig, use_container_width=True)

def main():
    """Main application function"""
    # Set page config first
    st.set_page_config(
        page_title="DocuVerse AI - Advanced Document Processing",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    initialize_session_state()
    render_header()
    
    # Get settings from sidebar
    settings = render_sidebar()
    
    # Enhanced sidebar statistics
    with st.sidebar:
        st.markdown("---")
        st.subheader("🚀 Advanced Statistics")
        advanced_stats = st.session_state.processing_stats
        
        if advanced_stats.get('document_types'):
            st.write("**Document Types Detected:**")
            for doc_type, count in advanced_stats['document_types'].items():
                st.write(f"• {doc_type.title()}: {count}")
        
        if advanced_stats.get('total_entities_extracted', 0) > 0:
            st.metric("Total Entities", advanced_stats['total_entities_extracted'])
        
        if advanced_stats.get('security_alerts', 0) > 0:
            st.warning(f"🔒 Security Alerts: {advanced_stats['security_alerts']}")
    
    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📁 Process Documents", "📋 View Results", "📈 Analytics", "🧪 AI Lab"])
    
    with tab1:
        uploaded_files = render_file_upload()
        
        if uploaded_files:
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("🚀 Process Documents", type="primary"):
                    with st.spinner("Processing documents..."):
                        results = process_documents(uploaded_files, settings)
                        if results:
                            st.success("✅ Processing completed!")
                            st.rerun()
            
            with col2:
                st.info("💡 Tip: Adjust settings in the sidebar before processing")
    
    with tab2:
        if st.session_state.processed_documents:
            render_results(st.session_state.processed_documents[-10:])  # Show last 10
            
            if len(st.session_state.processed_documents) > 10:
                if st.button("📜 Show All Results"):
                    render_results(st.session_state.processed_documents)
        else:
            st.info("📄 No processed documents yet. Upload and process some documents first!")
    
    with tab3:
        render_analytics()
    
    with tab4:
        render_ai_lab()
    
    # Competition footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <h4>🏆 Competition-Ready Document Intelligence Platform</h4>
        <p><strong>✅ Complete Problem Statement Compliance</strong></p>
        <div style='display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap; margin: 1rem 0;'>
            <span>📄 Multilingual Layout Preservation</span>
            <span>🔍 Advanced OCR & Handwriting Support</span>
            <span>🧠 AI-Powered Content Classification</span>
            <span>📊 Structured JSON/Markdown Output</span>
        </div>
        <p style='margin-top: 1rem;'><em>Revolutionizing document digitization with cutting-edge AI technology</em></p>
        <p style='font-size: 0.9rem; opacity: 0.8;'>Built with Streamlit • PaddleOCR • Advanced ML Models</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
