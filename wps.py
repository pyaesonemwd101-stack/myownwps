import streamlit as st
import datetime
import time
import base64
import requests
from streamlit_quill import st_quill

# App Configuration optimized for High Performance & Large Documents
st.set_page_config(
    page_title="Myanmar AI WPS - Pro", 
    page_icon="✍️", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- PRO WORD PROCESSOR STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Pyidaungsu&display=swap');
    
    .main { background-color: #f4f7f9; }
    
    /* Optimized for extremely large text blocks */
    .ql-editor {
        min-height: 80vh !important;
        font-family: 'Pyidaungsu', sans-serif !important;
        font-size: 18px !important;
        line-height: 1.8 !important;
        padding: 40px !important;
        background: white !important;
        max-width: 900px;
        margin: 0 auto;
        box-shadow: 0 0 20px rgba(0,0,0,0.05);
    }
    
    /* Mobile/APK Optimization */
    @media (max-width: 768px) {
        .ql-editor { padding: 20px !important; font-size: 16px !important; }
        .stButton button { width: 100% !important; }
    }

    /* Fixed Toolbar for better UX */
    .ql-toolbar {
        position: sticky;
        top: 0;
        z-index: 1000;
        background: white !important;
        border-bottom: 1px solid #ddd !important;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_KEY = ""  # Managed by environment
MODEL_ID = "gemini-2.5-flash-preview-09-2025"

# --- INITIALIZE ALL SESSION STATE VARIABLES ---
# This prevents the AttributeError: st.session_state has no attribute 'reset_key'
if 'library' not in st.session_state:
    st.session_state.library = {}
if 'active_doc' not in st.session_state:
    st.session_state.active_doc = "Untitled_Project"
if 'content_buffer' not in st.session_state:
    st.session_state.content_buffer = ""
if 'reset_trigger' not in st.session_state:
    st.session_state.reset_trigger = 0
if 'reset_key' not in st.session_state:
    st.session_state.reset_key = 0

def transcribe_ai_pro(audio_bytes, lang):
    """AI Voice to Text - Context Aware for Novels"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent?key={API_KEY}"
    encoded = base64.b64encode(audio_bytes).decode('utf-8')
    prompt = f"Transcribe this {lang} audio for a novel. Use formal Myanmar literary style. Output text only."
    
    payload = {
        "contents": [{"parts": [{"text": prompt}, {"inlineData": {"mimeType": "audio/wav", "data": encoded}}]}]
    }

    try:
        response = requests.post(url, json=payload, timeout=90)
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception as e:
        return f"⚠️ Error: {str(e)}"
    return "⚠️ Failed to process audio."

# --- TOOLBAR & NAVIGATION ---
with st.sidebar:
    st.title("📂 File Manager")
    new_doc_name = st.text_input("Project Name", value=st.session_state.active_doc)
    if st.button("➕ New Project"):
        st.session_state.active_doc = new_doc_name
        st.session_state.content_buffer = ""
        st.session_state.reset_trigger += 1
        st.rerun()
    
    st.divider()
    st.subheader("📚 Saved Projects")
    for doc_name in st.session_state.library.keys():
        if st.button(f"📖 {doc_name}", key=f"load_{doc_name}"):
            st.session_state.active_doc = doc_name
            st.session_state.content_buffer = st.session_state.library[doc_name]
            st.session_state.reset_trigger += 1
            st.rerun()

# --- MAIN EDITOR AREA ---
st.title(f"📝 {st.session_state.active_doc}")

# Ensure the app doesn't crash on empty buffers
if st.session_state.content_buffer is None:
    st.session_state.content_buffer = ""

# High-Performance Editor Implementation
editor_content = st_quill(
    value=st.session_state.content_buffer,
    placeholder="စတင်ရေးသားပါ...",
    key=f"editor_v3_{st.session_state.reset_key}_{st.session_state.reset_trigger}",
    toolbar=[
        ['bold', 'italic', 'underline'],
        [{'size': ['small', False, 'large', 'huge']}],
        [{'color': []}, {'background': []}],
        [{'list': 'ordered'}, {'list': 'bullet'}],
        ['clean']
    ]
)

# Update buffer on change
if editor_content != st.session_state.content_buffer:
    st.session_state.content_buffer = editor_content
    # Auto-save to library
    st.session_state.library[st.session_state.active_doc] = editor_content

# --- BOTTOM ACTION BAR (Mobile Friendly) ---
st.divider()
col_mic, col_stats, col_export = st.columns([1, 1, 1])

with col_mic:
    audio_data = st.audio_input("🎤 Voice Input")
    if audio_data:
        with st.spinner("AI Transcribing..."):
            text_part = transcribe_ai_pro(audio_data.read(), "Myanmar")
            if "⚠️" not in text_part:
                st.session_state.content_buffer += f"<p>{text_part}</p>"
                st.session_state.reset_trigger += 1
                st.rerun()

with col_stats:
    # Large word count calculator
    raw_text = st.session_state.content_buffer.replace("<p>", "").replace("</p>", " ")
    words = len(raw_text.split())
    st.metric("Total Word Count", f"{words:,}")

with col_export:
    if st.button("💾 Save to Library"):
        st.session_state.library[st.session_state.active_doc] = st.session_state.content_buffer
        st.success("Project Saved!")
    
    st.download_button(
        "📥 Export as .doc",
        data=st.session_state.content_buffer,
        file_name=f"{st.session_state.active_doc}.doc",
        mime="application/msword",
        use_container_width=True
    )
