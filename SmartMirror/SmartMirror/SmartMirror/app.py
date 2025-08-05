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

# Import custom modules
from core.document_processor import DocumentProcessor
from utils.file_handler import FileHandler
from config.settings import SUPPORTED_FORMATS, MAX_FILE_SIZE

def initialize_session_state():
    """Initialize session state variables"""
    if 'processed_documents' not in st.session_state:
        st.session_state.processed_documents = []
    if 'processing_stats' not in st.session_state:
        st.session_state.processing_stats = {
            'total_processed': 0,
            'languages_detected': set(),
            'processing_times': []
        }

def render_header():
    """Render the application header"""
    st.set_page_config(
        page_title="DocuVerse AI - Advanced Document Processing",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🚀 DocuVerse AI")
    st.markdown("""
    ### Next-Generation AI Document Processing Platform
    
    **Revolutionary document digitization with advanced OCR, layout analysis, and intelligent content extraction supporting 100+ languages**
    
    ✨ **Features:**
    - 📄 Multi-format support (PDF, DOCX, PPT, Images)
    - 🌍 100+ language detection and processing
    - 🧠 AI-powered layout analysis and content classification
    - 📊 Smart table and chart extraction
    - 🎯 Perfect structure preservation
    - 📝 Markdown and JSON output with rich metadata
    """)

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
            'generate_summary': generate_summary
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

def process_documents(files, settings):
    """Process uploaded documents"""
    if not files:
        return
    
    processor = DocumentProcessor()
    file_handler = FileHandler()
    
    # Create progress bars
    overall_progress = st.progress(0)
    status_text = st.empty()
    
    results = []
    
    for i, file in enumerate(files):
        start_time = time.time()
        
        try:
            status_text.text(f"Processing {file.name}...")
            
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.name).suffix) as tmp_file:
                tmp_file.write(file.getvalue())
                tmp_file_path = tmp_file.name
            
            # Process document
            result = processor.process_document(
                tmp_file_path,
                settings
            )
            
            # Clean up temp file
            os.unlink(tmp_file_path)
            
            processing_time = time.time() - start_time
            
            # Update statistics
            st.session_state.processing_stats['total_processed'] += 1
            st.session_state.processing_stats['processing_times'].append(processing_time)
            if 'detected_languages' in result:
                st.session_state.processing_stats['languages_detected'].update(result['detected_languages'])
            
            result['filename'] = file.name
            result['processing_time'] = processing_time
            results.append(result)
            
        except Exception as e:
            st.error(f"Error processing {file.name}: {str(e)}")
            results.append({
                'filename': file.name,
                'error': str(e),
                'processing_time': time.time() - start_time
            })
        
        # Update progress
        overall_progress.progress((i + 1) / len(files))
    
    status_text.text("✅ Processing complete!")
    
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

def main():
    """Main application function"""
    initialize_session_state()
    render_header()
    
    # Get settings from sidebar
    settings = render_sidebar()
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["📁 Process Documents", "📋 View Results", "📈 Analytics"])
    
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
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🚀 DocuVerse AI - Powered by Advanced AI & Machine Learning</p>
        <p>Built with ❤️ using Streamlit, PaddleOCR, and cutting-edge AI models</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
