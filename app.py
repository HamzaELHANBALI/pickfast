import streamlit as st
from utils.transcript import (
    get_transcript_from_youtube, 
    extract_video_id, 
    get_transcript_from_uploaded_file,
    get_file_hash
)
from utils.openai_api import analyze_product_review
from utils.cache import load_from_cache, save_to_cache
import json
import tempfile
import os

st.set_page_config(
    page_title="PickFast - Product Review Analyzer",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
        color: #1f2937;
        font-size: 2.5rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        text-align: center;
        color: #6b7280;
        padding-bottom: 1.5rem;
        font-size: 1.1rem;
        font-weight: 400;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
        color: #333 !important;
    }
    .product-card {
        padding: 1.5rem;
        margin: 1rem 0;
        border-radius: 0.75rem;
        background-color: #ffffff;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
        color: #1f2937 !important;
    }
    .product-card h3 {
        color: #1f2937 !important;
        margin-top: 0;
    }
    /* Section titles - closer to their content, further from previous section */
    .section-title {
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
        font-weight: 600;
        font-size: 1.05rem;
    }
    .section-title:first-of-type {
        margin-top: 1rem;
    }
    .pros-box {
        background-color: #ecfdf5;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #10b981;
        margin-top: 0.25rem;
        margin-bottom: 0;
        color: #065f46 !important;
        font-weight: 500;
    }
    .pros-box ul, .pros-box li {
        color: #065f46 !important;
        margin: 0.5rem 0;
    }
    .cons-box {
        background-color: #fef2f2;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ef4444;
        margin-top: 0.25rem;
        margin-bottom: 0;
        color: #991b1b !important;
        font-weight: 500;
    }
    .cons-box ul, .cons-box li {
        color: #991b1b !important;
        margin: 0.5rem 0;
    }
    .specs-box {
        background-color: #eff6ff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #3b82f6;
        margin-top: 0.25rem;
        margin-bottom: 0;
        color: #1e40af !important;
        font-weight: 500;
    }
    .specs-box ul, .specs-box li {
        color: #1e40af !important;
        margin: 0.5rem 0;
    }
    .pricing-box {
        background-color: #fffbeb;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #f59e0b;
        margin-top: 0.25rem;
        margin-bottom: 0;
        color: #92400e !important;
        font-weight: 600;
    }
    .pricing-box strong {
        color: #92400e !important;
        font-weight: 700;
    }
    .conclusion-card {
        padding: 1.5rem;
        border-radius: 0.75rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        height: 3rem;
        font-size: 1.1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    /* Ensure all text in boxes is readable */
    .pros-box *, .cons-box *, .specs-box *, .pricing-box * {
        color: inherit !important;
    }
    /* Better contrast for product summary and text */
    .product-card p {
        color: #1f2937 !important;
        line-height: 1.6;
    }
    .product-card strong {
        color: #111827 !important;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🛍️ PickFast</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Analyze product reviews and comparisons from YouTube videos</p>', unsafe_allow_html=True)

# Cache configuration - Dual caching: Streamlit (in-memory) + local file (persistent)
@st.cache_data(ttl=3600)  # Streamlit cache for speed (1 hour)
def get_cached_youtube_transcript(video_id: str, url: str):
    """Cached YouTube transcript fetching with persistent local cache."""
    # Check local file cache first (survives app restarts)
    cached = load_from_cache('transcript', video_id, ttl=3600)
    if cached is not None:
        return cached
    
    # Not in cache, fetch transcript from YouTube
    transcript = get_transcript_from_youtube(url)
    
    # Save to local cache for persistence
    if not transcript.startswith("Error"):
        save_to_cache('transcript', video_id, transcript)
    
    return transcript

@st.cache_data(ttl=3600)  # Streamlit cache for speed (1 hour)
def get_cached_uploaded_transcript(file_hash: str):
    """Cached uploaded file transcript with persistent local cache."""
    # Check local file cache first (survives app restarts)
    cached = load_from_cache('transcript', file_hash, ttl=3600)
    if cached is not None:
        return cached
    
    # If not in cache, we need to get the file bytes from the caller
    # This function is called with just the hash, so we need to handle it differently
    # For now, return None to indicate we need to fetch
    return None

def process_uploaded_file(file_hash: str, file_bytes: bytes):
    """Process uploaded file and return transcript."""
    # Check local file cache first
    cached = load_from_cache('transcript', file_hash, ttl=3600)
    if cached is not None:
        return cached
    
    # Not in cache, transcribe file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
        tmp_file.write(file_bytes)
        tmp_path = tmp_file.name
    
    try:
        # Create a file-like object for get_transcript_from_uploaded_file
        class FileWrapper:
            def __init__(self, path, name):
                self.path = path
                self.name = name
            def getvalue(self):
                with open(self.path, 'rb') as f:
                    return f.read()
        
        file_wrapper = FileWrapper(tmp_path, 'uploaded_file')
        transcript = get_transcript_from_uploaded_file(file_wrapper)
        
        # Save to local cache for persistence
        if not transcript.startswith("Error"):
            save_to_cache('transcript', file_hash, transcript)
        
        return transcript
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@st.cache_data(ttl=86400)  # Streamlit cache for speed (24 hours)
def get_cached_analysis(cache_key: str, transcript: str):
    """Cached OpenAI analysis with persistent local file cache."""
    # Check local file cache first (survives app restarts)
    cached = load_from_cache('analysis', cache_key, ttl=86400)
    if cached is not None:
        return cached
    
    # Not in cache, call OpenAI API
    try:
        analysis = analyze_product_review(transcript)
        
        # Save to local cache for persistence
        save_to_cache('analysis', cache_key, analysis)
        
        return analysis
    except Exception as e:
        raise Exception(f"Error calling OpenAI API: {e}")

# Input section
st.markdown("---")
st.markdown("### 📺 Input Source")

# Tabs for YouTube URL or File Upload
tab1, tab2 = st.tabs(["YouTube URL", "Upload Video/Audio"])

with tab1:
    url = st.text_input(
        "📺 YouTube Video URL", 
        placeholder="https://www.youtube.com/watch?v=...",
        label_visibility="visible",
        key="youtube_url"
    )
    
    st.markdown(
        '<div class="info-box" style="color: #333; background-color: #e8f4f8; padding: 1rem; border-radius: 0.5rem; border-left: 4px solid #667eea; margin-bottom: 1rem;">'
        '<span style="color: #333;"><strong>💡 Tip:</strong> Supports French and English videos. Results are cached for 24 hours to save tokens!</span>'
        '</div>', 
        unsafe_allow_html=True
    )

with tab2:
    uploaded_file = st.file_uploader(
        "📁 Upload Video or Audio File",
        type=['mp4', 'mp3', 'wav', 'm4a', 'avi', 'mov', 'webm'],
        help="Upload a video or audio file to analyze. Audio will be transcribed using Whisper."
    )
    
    st.markdown(
        '<div class="info-box" style="color: #333; background-color: #e8f4f8; padding: 1rem; border-radius: 0.5rem; border-left: 4px solid #667eea; margin-bottom: 1rem;">'
        '<span style="color: #333;"><strong>💡 Tip:</strong> Uploaded files are processed using Whisper. Supported formats: MP4, MP3, WAV, M4A, AVI, MOV, WebM</span>'
        '</div>', 
        unsafe_allow_html=True
    )

col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
with col_btn2:
    analyze_button = st.button("🚀 Analyze Review", type="primary", use_container_width=True)

if analyze_button:
    transcript = None
    cache_key = None
    
    # Determine source and get transcript
    if url:
        try:
            video_id = extract_video_id(url)
            cache_key = video_id
            with st.spinner("Fetching transcript from YouTube..."):
                transcript = get_cached_youtube_transcript(video_id, url)
        except Exception as e:
            st.error(f"Invalid YouTube URL: {e}")
            st.stop()
    elif uploaded_file:
        # Generate cache key from file hash
        file_bytes = uploaded_file.getvalue()
        import hashlib
        cache_key = hashlib.md5(file_bytes).hexdigest()
        
        # Check Streamlit cache first
        cached_transcript = get_cached_uploaded_transcript(cache_key)
        
        if cached_transcript is not None:
            transcript = cached_transcript
        else:
            with st.spinner("Transcribing uploaded file (this may take a while)..."):
                transcript = process_uploaded_file(cache_key, file_bytes)
    else:
        st.warning("Please enter a YouTube URL or upload a file")
        st.stop()
    
    if transcript.startswith("Error"):
        st.error("❌ **Transcript Error**")
        error_lines = transcript.split("\n")
        for line in error_lines:
            if line.strip():
                if line.strip().startswith("Error:"):
                    st.warning(line.strip())
                elif any(bullet in line for bullet in ["•", "-", "Solutions:", "What you can do:"]):
                    st.markdown(f"• {line.strip()}")
                else:
                    st.info(line.strip())
    else:
        # Get cached analysis
        with st.spinner("🤖 Analyzing product review with AI..."):
            try:
                analysis_json = get_cached_analysis(cache_key, transcript)
                analysis = json.loads(analysis_json)
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.stop()

        st.markdown("---")
        
        # Video metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            if url:
                video_id = extract_video_id(url)
                st.metric("📹 Video ID", video_id[:20] + "..." if len(video_id) > 20 else video_id)
            else:
                st.metric("📁 File", uploaded_file.name[:20] + "..." if len(uploaded_file.name) > 20 else uploaded_file.name)
        with col2:
            products = analysis.get("products", [])
            st.metric("📦 Products Found", len(products) if products else 0)
        with col3:
            transcript_length = len(transcript.split())
            st.metric("📝 Transcript Words", f"{transcript_length:,}")

        # Display Products
        st.markdown("---")
        st.markdown("### 📦 Products Analyzed")
        
        if not products:
            st.warning("⚠️ No products found in this review.")
        else:
            st.info(f"📊 Found {len(products)} product(s) in this review")
            
            # Display each product
            for idx, product in enumerate(products, 1):
                product_name = product.get("name", "Unknown Product")
                summary = product.get("summary", "")
                pros = product.get("pros", [])
                cons = product.get("cons", [])
                specs = product.get("specs", [])
                pricing = product.get("pricing", "")
                timestamp = product.get("timestamp", "")
                
                with st.container():
                    st.markdown(
                        f"""
                        <div class="product-card">
                            <h3>📦 {product_name}</h3>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    if timestamp:
                        st.markdown(f"**⏱️ Timestamp:** `{timestamp}`")
                    
                    if summary:
                        st.markdown(f"**📝 Summary:** {summary}")
                    
                    # Pros
                    if pros:
                        st.markdown('<p class="section-title"><strong>✅ Pros:</strong></p>', unsafe_allow_html=True)
                        pros_html = "<ul>" + "".join([f"<li>{pro}</li>" for pro in pros]) + "</ul>"
                        st.markdown(
                            f'<div class="pros-box">{pros_html}</div>',
                            unsafe_allow_html=True
                        )
                    
                    # Cons
                    if cons:
                        st.markdown('<p class="section-title"><strong>❌ Cons:</strong></p>', unsafe_allow_html=True)
                        cons_html = "<ul>" + "".join([f"<li>{con}</li>" for con in cons]) + "</ul>"
                        st.markdown(
                            f'<div class="cons-box">{cons_html}</div>',
                            unsafe_allow_html=True
                        )
                    
                    # Specs
                    if specs:
                        st.markdown('<p class="section-title"><strong>⚙️ Specifications:</strong></p>', unsafe_allow_html=True)
                        specs_html = "<ul>" + "".join([f"<li>{spec}</li>" for spec in specs]) + "</ul>"
                        st.markdown(
                            f'<div class="specs-box">{specs_html}</div>',
                            unsafe_allow_html=True
                        )
                    
                    # Pricing
                    if pricing:
                        st.markdown('<p class="section-title"><strong>💰 Pricing:</strong></p>', unsafe_allow_html=True)
                        st.markdown(
                            f'<div class="pricing-box"><strong>{pricing}</strong></div>',
                            unsafe_allow_html=True
                        )
                
                if idx < len(products):
                    st.markdown("<br>", unsafe_allow_html=True)
        
        # Display Conclusion
        conclusion = analysis.get("conclusion", {})
        if conclusion:
            st.markdown("---")
            st.markdown("### 🎯 Reviewer Conclusion")
            
            recommendation = conclusion.get("recommendation", "")
            verdict = conclusion.get("verdict", "")
            key_takeaways = conclusion.get("key_takeaways", [])
            
            with st.container():
                conclusion_html = ""
                if recommendation:
                    conclusion_html += f"<p><strong>🏆 Recommendation:</strong> {recommendation}</p>"
                if verdict:
                    conclusion_html += f"<p><strong>⚖️ Verdict:</strong> {verdict}</p>"
                if key_takeaways:
                    takeaways_html = "<ul>" + "".join([f"<li>{takeaway}</li>" for takeaway in key_takeaways]) + "</ul>"
                    conclusion_html += f"<p><strong>🔑 Key Takeaways:</strong></p>{takeaways_html}"
                
                st.markdown(
                    f'<div class="conclusion-card"><p style="margin:0; font-size:1.1rem; line-height:1.8;">{conclusion_html}</p></div>',
                    unsafe_allow_html=True
                )
        
        # Sidebar with info
        with st.sidebar:
            st.markdown("### ℹ️ About PickFast")
            st.markdown("""
            **PickFast** analyzes product review videos to extract:
            - 📦 All products mentioned
            - ✅ Pros and cons for each
            - ⚙️ Specifications
            - 💰 Pricing information
            - 🎯 Final recommendations
            """)
            
            st.markdown("### ⚡ Features")
            st.markdown("""
            - 🌍 French & English support
            - 📁 YouTube & file upload
            - 💾 Smart caching (24h)
            - 🤖 Powered by GPT-4o-mini
            - ⚡ Fast & efficient
            """)
            
            st.markdown("### 🔒 Privacy")
            st.markdown("""
            - API keys stay secure
            - No video data stored
            - Cached locally only
            """)

