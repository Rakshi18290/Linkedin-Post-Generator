import os
import streamlit as st
from dotenv import load_dotenv
import llm_engine
from rag_engine import RAGEngine

# Load environment variables from .env if present
load_dotenv()

# --- GEMINI API KEY CONFIGURATION ---
# Replace the placeholder string below with your actual Gemini API Key.
# Alternatively, you can define it as GEMINI_API_KEY in your .env file.
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"

# App Configuration
st.set_page_config(
    page_title="LinkedIn Post Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize engines
@st.cache_resource
def get_rag_engine():
    return RAGEngine()

rag_engine = get_rag_engine()

# --- CUSTOM CSS FOR PREMIUM GLASSMORPHIC THEME ---
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Dark glassmorphic background for the app */
    .stApp {
        background-color: #0E131F;
        background-image: radial-gradient(circle at 10% 20%, rgba(4, 28, 62, 0.8) 0%, rgba(14, 19, 31, 1) 90%);
        color: #F1F5F9 !important;
    }
    
    /* ENFORCE TEXT VISIBILITY FOR ALL HEADINGS, PARAGRAPHS, LABELS AND WIDGETS */
    h1, h2, h3, h4, h5, h6 {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    
    /* Enforce white color for standard text elements */
    .stApp p, .stApp span, .stApp label, .stApp li, .stApp small {
        color: #E2E8F0 !important;
    }
    
    /* Fix labels for widgets (selectbox, radio, textarea, file uploader) */
    div[data-testid="stWidgetLabel"] p {
        color: #F1F5F9 !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }
    
    /* Fix helper text under inputs */
    div[data-testid="stFormInstruction"], 
    div[data-testid="stMarkdownContainer"] p, 
    small {
        color: #94A3B8 !important;
    }
    
    /* Sidebar text color overrides */
    section[data-testid="stSidebar"] h3, 
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: #E2E8F0 !important;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.9) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }
    
    /* Premium Header */
    .app-header {
        text-align: center;
        padding: 20px 0 35px 0;
    }
    .app-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #60A5FA 0%, #3B82F6 50%, #1D4ED8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
        letter-spacing: -0.025em;
    }
    .app-subtitle {
        font-size: 1.1rem;
        color: #94A3B8 !important;
        font-weight: 400;
    }
    
    /* Cards and Containers */
    .glass-card {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.06);
        padding: 24px;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
        margin-bottom: 20px;
    }
    .rag-section {
        background: rgba(15, 23, 42, 0.5);
        border-left: 4px solid #3B82F6;
        border-radius: 4px 16px 16px 4px;
        padding: 20px;
        margin-top: 15px;
        margin-bottom: 15px;
    }
    
    /* Form fields and Textareas styling */
    div[data-baseweb="textarea"] {
        background-color: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
    }
    div[data-baseweb="textarea"] textarea {
        color: #FFFFFF !important;
    }
    div[data-baseweb="select"] {
        background-color: rgba(15, 23, 42, 0.6) !important;
        border-radius: 8px !important;
    }
    
    /* Tab headers active/inactive text styling */
    div[data-baseweb="tab-list"] button {
        color: #94A3B8 !important;
    }
    div[data-baseweb="tab-list"] button[aria-selected="true"] {
        color: #3B82F6 !important;
        font-weight: 700 !important;
    }
    
    /* Premium Styled Generate Button & Quick Iteration Buttons */
    div.stButton > button,
    div.stButton > button * {
        color: #FFFFFF !important;
    }
    div.stButton > button {
        background: linear-gradient(135deg, #0A66C2 0%, #1E82E6 100%) !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 14px 28px !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 20px rgba(10, 102, 194, 0.4) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        width: 100%;
        margin-top: 10px;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(30, 130, 230, 0.6) !important;
        background: linear-gradient(135deg, #1E82E6 0%, #4FA3FF 100%) !important;
    }
    div.stButton > button:active {
        transform: translateY(1px) !important;
    }
    
    /* LinkedIn Mock Post Card - Keep dark for realism! */
    .linkedin-card {
        background-color: #FFFFFF !important;
        color: #1F2937 !important;
        border-radius: 12px;
        border: 1px solid #E5E7EB;
        padding: 16px;
        font-family: -apple-system, system-ui, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", "Fira Sans", Ubuntu, Oxygen, "Oxygen Sans", Cantarell, "Droid Sans", "Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol", "Lucida Grande", Helvetica, Arial, sans-serif !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        margin: 10px 0;
    }
    
    /* Override global light colors for elements inside the LinkedIn Card */
    .stApp .linkedin-card * {
        color: #1F2937 !important;
    }
    
    /* Re-enforce white for avatar text */
    .stApp .linkedin-avatar,
    .stApp .linkedin-avatar * {
        color: #FFFFFF !important;
    }
    
    /* Re-enforce colors for specific preview fields */
    .stApp .linkedin-card .linkedin-title {
        color: #6B7280 !important;
    }
    
    .stApp .linkedin-card .linkedin-time {
        color: #9CA3AF !important;
    }
    
    .stApp .linkedin-card .linkedin-action-btn {
        color: #6B7280 !important;
    }
    
    .linkedin-header {
        display: flex;
        align-items: center;
        margin-bottom: 12px;
    }
    .linkedin-avatar {
        width: 48px;
        height: 48px;
        border-radius: 50%;
        background: linear-gradient(135deg, #0A66C2 0%, #00b4db 100%);
        color: white !important;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1.2rem;
        margin-right: 12px;
        border: 1px solid #E5E7EB;
    }
    .linkedin-avatar span {
        color: white !important;
    }
    .linkedin-user-details {
        display: flex;
        flex-direction: column;
    }
    .linkedin-name {
        font-weight: 700;
        font-size: 0.95rem;
        color: #1F2937 !important;
        margin: 0;
        line-height: 1.2;
    }
    .linkedin-name:hover {
        color: #0A66C2 !important;
        text-decoration: underline;
        cursor: pointer;
    }
    .linkedin-title {
        font-size: 0.75rem;
        color: #6B7280 !important;
        margin: 0;
    }
    .linkedin-time {
        font-size: 0.72rem;
        color: #9CA3AF !important;
        margin-top: 2px;
        display: flex;
        align-items: center;
    }
    .linkedin-content {
        font-size: 0.9rem;
        line-height: 1.5;
        white-space: pre-wrap;
        color: #1F2937 !important;
        margin-bottom: 15px;
    }
    .linkedin-divider {
        height: 1px;
        background-color: #F3F4F6;
        margin: 12px -16px;
    }
    .linkedin-actions {
        display: flex;
        justify-content: space-between;
        margin-top: 8px;
        padding: 0 8px;
    }
    .linkedin-action-btn {
        display: flex;
        align-items: center;
        font-size: 0.85rem;
        font-weight: 600;
        color: #6B7280 !important;
        cursor: pointer;
        padding: 8px;
        border-radius: 4px;
        transition: background-color 0.2s;
    }
    .linkedin-action-btn:hover {
        background-color: #F3F4F6;
        color: #1F2937 !important;
    }

    /* Metric Score Gauges */
    .metric-badge-container {
        display: flex;
        justify-content: space-around;
        gap: 15px;
        margin-bottom: 25px;
    }
    .metric-badge {
        flex: 1;
        text-align: center;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        background: rgba(15, 23, 42, 0.4);
    }
    .metric-val {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 4px;
    }
    .metric-label {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
        font-weight: 600;
    }
    .score-high { color: #10B981; text-shadow: 0 0 10px rgba(16, 185, 129, 0.2); }
    .score-medium { color: #F59E0B; text-shadow: 0 0 10px rgba(245, 158, 11, 0.2); }
    .score-low { color: #EF4444; text-shadow: 0 0 10px rgba(239, 68, 68, 0.2); }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
if "vector_store" not in st.session_state:
    st.session_state.vector_store = []
if "embedded_files_hash" not in st.session_state:
    # Used to track if we need to rebuild the RAG index
    st.session_state.embedded_files_hash = ""
if "generated_post" not in st.session_state:
    st.session_state.generated_post = ""
if "post_analysis" not in st.session_state:
    st.session_state.post_analysis = None
if "current_tone" not in st.session_state:
    st.session_state.current_tone = ""
if "current_length" not in st.session_state:
    st.session_state.current_length = ""
if "current_language" not in st.session_state:
    st.session_state.current_language = ""

# --- HEADER SECTION ---
st.markdown("""
<div class="app-header">
    <div class="app-title">LinkedIn Post Generator</div>
    <div class="app-subtitle">Generate viral-ready LinkedIn posts</div>
</div>
""", unsafe_allow_html=True)

# --- SIDEBAR: CONFIGURATIONS ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png", width=60)
    st.markdown("### 🛠️ AI Engine Status")
    
    # Get active API key from env or the code constant
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key and env_key not in ["YOUR_GEMINI_API_KEY", "your_gemini_api_key_here", ""]:
        active_api_key = env_key
    else:
        active_api_key = GEMINI_API_KEY
        
    if active_api_key in ["YOUR_GEMINI_API_KEY", "your_gemini_api_key_here", ""]:
        active_api_key = ""
        
    st.session_state.active_api_key_stored = active_api_key
    
    if active_api_key:
        st.markdown('<div style="color: #10B981; font-weight: 600; padding: 8px 12px; background: rgba(16, 185, 129, 0.1); border-radius: 8px; border: 1px solid rgba(16, 185, 129, 0.2); margin-bottom: 15px;">🔑 API Key Active</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="color: #EF4444; font-weight: 600; padding: 8px 12px; background: rgba(239, 68, 68, 0.1); border-radius: 8px; border: 1px solid rgba(239, 68, 68, 0.2); margin-bottom: 15px;">⚠️ API Key Missing<br><span style="font-size: 0.8rem; font-weight: 400; color: #94A3B8;">Please set GEMINI_API_KEY in app.py or a .env file</span></div>', unsafe_allow_html=True)
        
    st.markdown("---")
    st.markdown("### ✍️ Post Preferences")
    
    post_length = st.selectbox(
        "Post Length",
        options=["Short (~100 words)", "Medium (~250 words)", "Long (~500 words)"],
        index=1
    )
    # Simplify value
    length_clean = post_length.split(" ")[0]
    
    post_language = st.selectbox(
        "Post Language",
        options=["English", "Spanish", "French", "German", "Hindi", "Portuguese", "Japanese", "Arabic"],
        index=0
    )
    
    post_tone = st.selectbox(
        "Post Tone / Voice",
        options=["Thought Leader", "Bold & Inspirational", "Professional & Informative", "Casual & Friendly", "Humorous & Witty"],
        index=0
    )
    
    st.markdown("---")
    st.markdown("### 👤 Preview Profile")
    preview_name = st.text_input(
        "Preview Name",
        value="LinkedIn Creator AI",
        help="This name will appear in the LinkedIn Feed Preview."
    )
    preview_headline = st.text_input(
        "Preview Headline",
        value="Ghostwriter Assistant",
        help="This headline will appear below the name in the LinkedIn Feed Preview."
    )
    
    st.markdown("---")
    st.markdown("### 📚 RAG Learning Mode")
    rag_mode = st.radio(
        "RAG Source Style",
        options=["Built-in Viral Styles (Fast)", "Upload Custom Samples (PDF/TXT)"],
        index=0
    )
    
    # Store settings in session state
    st.session_state.current_tone = post_tone
    st.session_state.current_length = length_clean
    st.session_state.current_language = post_language

# --- REFINE CALLBACK METHOD ---
def refine_post_callback(action_type: str):
    api_key = st.session_state.get("active_api_key_stored", "")
    if not api_key:
        st.session_state.refine_error = "API key not found. Please input a key in the sidebar."
        return
        
    post_content = st.session_state.get("edited_post_area", st.session_state.generated_post)
    if not post_content:
        st.session_state.refine_error = "No post content found to refine."
        return
        
    action_prompts = {
        "emoji": "Incorporate more engaging and relevant emojis inside the paragraphs and next to bullet points to maximize visual appeal, keeping original content intact.",
        "hook": "Rewrite the hook (the first 1-2 lines) to be extremely compelling, curiosity-inducing, or bold, making it impossible not to click 'see more'.",
        "shorten": "Make all paragraphs extremely short (max 1 sentence) and break long sentences into punchy fragments to optimize for mobile scrolling speed."
    }
    
    action = action_prompts.get(action_type)
    if not action:
        return
        
    try:
        import google.generativeai as genai
        import llm_engine
        
        genai.configure(api_key=api_key)
        
        refine_prompt = f"""
        You are a LinkedIn post optimizer. Tweak the following LinkedIn post according to this instruction:
        INSTRUCTION: "{action}"
        
        ORIGINAL POST:
        \"\"\"
        {post_content}
        \"\"\"
        
        Return only the updated post copy. Do not include quotes, wrappers, or conversational text.
        """
        model = genai.GenerativeModel("models/gemini-2.5-flash")
        refine_response = model.generate_content(refine_prompt)
        
        refined_text = refine_response.text.strip()
        st.session_state.generated_post = refined_text
        st.session_state["edited_post_area"] = refined_text
        
        # Re-run performance evaluation
        analysis_results = llm_engine.analyze_post_performance(
            post_text=refined_text,
            api_key=api_key
        )
        st.session_state.post_analysis = analysis_results
    except Exception as e:
        st.session_state.refine_error = f"Refinement failed: {e}"

# --- MAIN PAGE LAYOUT ---
col_input, col_output = st.columns([11, 12], gap="large")

with col_input:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 💡 What is your post about?")
    
    topic_input = st.text_area(
        "Describe your post topic, story, or idea in detail:",
        height=180,
        placeholder="e.g. 'I just transitioned from software developer to product manager. Write about the key challenges, how product thinking differs from engineering, and a key lesson I learned about cross-functional alignment.'"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # RAG File Upload Panel
    uploaded_files_data = []
    if rag_mode == "Upload Custom Samples (PDF/TXT)":
        st.markdown('<div class="glass-card rag-section">', unsafe_allow_html=True)
        st.markdown("### 📤 Teach the AI Your Personal Voice")
        st.markdown("<small style='color: #94A3B8;'>Upload PDF/TXT documents containing your past successful posts, newsletters, or company documentation. Our RAG engine will chunk, embed, and query them to copy your exact formatting, pacing, and vocabulary.</small>", unsafe_allow_html=True)
        
        uploaded_files = st.file_uploader(
            "Upload files (.pdf, .txt)",
            type=["pdf", "txt"],
            accept_multiple_files=True
        )
        
        if uploaded_files:
            # Create a simple hash representation of uploaded files to detect changes
            files_hash = "|".join([f"{f.name}_{f.size}" for f in uploaded_files])
            
            # Read files into bytes memory
            for f in uploaded_files:
                uploaded_files_data.append((f.name, f.read(), f.type))
                
            # If files have changed or vector store is empty, trigger a rebuild
            if files_hash != st.session_state.embedded_files_hash or not st.session_state.vector_store:
                if not active_api_key:
                    st.warning("⚠️ Please provide a Gemini API Key in the sidebar to process custom uploads.")
                else:
                    with st.spinner("🧠 Embedding and building RAG style index..."):
                        try:
                            # Build index
                            st.session_state.vector_store = rag_engine.build_vector_store(
                                active_api_key, 
                                uploaded_files_data
                            )
                            st.session_state.embedded_files_hash = files_hash
                            st.toast(f"✅ Style learning complete! Vectorized {len(st.session_state.vector_store)} style chunks.", icon="🎉")
                        except Exception as e:
                            st.error(f"Failed to process files: {e}")
            
            st.success(f"📚 Active: Learning from {len(uploaded_files)} files ({len(st.session_state.vector_store)} chunks).")
        else:
            st.session_state.vector_store = []
            st.session_state.embedded_files_hash = ""
            st.info("ℹ️ Upload past writing to activate personalized style matching. Otherwise, we will use default viral formulas.")
            
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        # For default mode, we load default templates if vector store is empty
        if not st.session_state.vector_store or "uploaded" in "".join([item.get("id", "") for item in st.session_state.vector_store]):
            if active_api_key:
                with st.spinner("⚡ Loading built-in viral templates into RAG store..."):
                    st.session_state.vector_store = rag_engine.build_vector_store(active_api_key, None)
                    st.session_state.embedded_files_hash = "defaults"
    
    # Generate Trigger
    generate_btn = st.button("🚀 Generate Engaging Post")
    
    # Action for Generate
    if generate_btn:
        if not active_api_key:
            st.error("❌ Gemini API Key is required to generate posts! Please add one in the sidebar.")
        elif not topic_input.strip():
            st.error("❌ Please enter a topic or post idea before generating.")
        else:
            with st.spinner("✍️ Brainstorming hooks, structuring, and ghostwriting post..."):
                try:
                    # 1. Retrieve RAG style references
                    retrieved_refs = rag_engine.retrieve_references(
                        query=topic_input,
                        vector_store=st.session_state.vector_store,
                        api_key=active_api_key,
                        top_k=2
                    )
                    
                    # Store retrieved references in session state to show user
                    st.session_state.active_references = retrieved_refs
                    
                    # 2. Call LLM to generate
                    generated_text = llm_engine.generate_linkedin_post(
                        topic=topic_input,
                        length=length_clean,
                        language=post_language,
                        tone=post_tone,
                        style_references=retrieved_refs,
                        api_key=active_api_key
                    )
                    st.session_state.generated_post = generated_text
                    st.session_state["edited_post_area"] = generated_text
                    
                    # 3. Analyze Generated Post
                    analysis_results = llm_engine.analyze_post_performance(
                        post_text=generated_text,
                        api_key=active_api_key
                    )
                    st.session_state.post_analysis = analysis_results
                    st.toast("🔥 Ghostwritten post generated successfully!", icon="📝")
                except Exception as e:
                    st.error(f"Generation error: {e}")

# --- OUTPUT DISPLAY SECTION ---
with col_output:
    if not st.session_state.generated_post:
        # Welcome Box
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 50px 20px;">
            <h2 style="color: #60A5FA; font-weight: 700;">Your Post Workspace</h2>
            <p style="color: #94A3B8; font-size: 1rem; max-width: 450px; margin: 0 auto 25px auto;">
                Provide a topic, select your settings, and upload your voice samples to generate a professional, high-impact LinkedIn post.
            </p>
            <div style="font-size: 4rem;">✍️</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Layout with Tabs
        tab_editor, tab_preview, tab_metrics, tab_rag_info = st.tabs([
            "📝 Post Editor", 
            "👀 LinkedIn Feed Preview", 
            "📈 AI Performance Scores",
            "🧠 RAG Style Sources"
        ])
        
        # --- TAB 1: POST EDITOR ---
        with tab_editor:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("### 📝 Edit and Copy Your Post")
            
            # Interactive editable text area containing the post
            edited_post = st.text_area(
                "Tweak or edit the generated copy:",
                value=st.session_state.generated_post,
                height=350,
                key="edited_post_area"
            )
            st.session_state.generated_post = edited_post
            
            # Code block for extremely easy click-to-copy
            st.markdown("#### 📋 Raw Markdown Code (Click icon in top-right to copy)")
            st.code(edited_post, language="text")
            
            # AI Quick Refinement Panel
            st.markdown("---")
            st.markdown("### 🔄 Quick Iterations & Refinements")
            st.markdown("<small style='color: #94A3B8;'>Click a button below to quickly tweak the current draft using AI.</small>", unsafe_allow_html=True)
            
            # Display any refinement error inside tab
            if st.session_state.get("refine_error"):
                st.error(st.session_state.refine_error)
                st.session_state.refine_error = None

            col_ref1, col_ref2, col_ref3 = st.columns(3)
            with col_ref1:
                st.button(
                    "✨ Add More Emojis", 
                    on_click=refine_post_callback, 
                    args=("emoji",),
                    disabled=not active_api_key
                )
            with col_ref2:
                st.button(
                    "🪝 Punchier Hook", 
                    on_click=refine_post_callback, 
                    args=("hook",),
                    disabled=not active_api_key
                )
            with col_ref3:
                st.button(
                    "✂️ Shorten Sentences", 
                    on_click=refine_post_callback, 
                    args=("shorten",),
                    disabled=not active_api_key
                )
            st.markdown('</div>', unsafe_allow_html=True)
            
        # --- TAB 2: LINKEDIN PREVIEW ---
        with tab_preview:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("### 👀 LinkedIn Desktop Preview")
            
            # Format text for LinkedIn card representation
            formatted_text = st.session_state.generated_post
            
            # Create the LinkedIn mock layout
            # Extract initials from the preview name
            initials = "".join([part[0] for part in preview_name.split() if part])[:2].upper()
            if not initials:
                initials = "AI"
                
            sub = f"{preview_headline} • Tone: {post_tone}"
            
            st.markdown(f"""
            <div class="linkedin-card">
                <div class="linkedin-header">
                    <div class="linkedin-avatar"><span>{initials}</span></div>
                    <div class="linkedin-user-details">
                        <span class="linkedin-name">{preview_name}</span>
                        <span class="linkedin-title">{sub}</span>
                        <span class="linkedin-time">1h • 🌐</span>
                    </div>
                </div>
                <div class="linkedin-content">{formatted_text}</div>
                <div class="linkedin-divider"></div>
                <div class="linkedin-actions">
                    <div class="linkedin-action-btn">👍 Like</div>
                    <div class="linkedin-action-btn">💬 Comment</div>
                    <div class="linkedin-action-btn">🔄 Repost</div>
                    <div class="linkedin-action-btn">✈️ Send</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
        # --- TAB 3: PERFORMANCE METRICS ---
        with tab_metrics:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("### 📈 AI Performance Evaluation")
            
            analysis = st.session_state.post_analysis
            if analysis:
                # Helper to assign color based on score
                def get_score_class(score):
                    if score >= 80: return "score-high"
                    elif score >= 60: return "score-medium"
                    return "score-low"
                
                h_class = get_score_class(analysis.get("hook_score", 0))
                r_class = get_score_class(analysis.get("readability_score", 0))
                e_class = get_score_class(analysis.get("engagement_score", 0))
                
                # Render beautiful custom metric widgets
                st.markdown(f"""
                <div class="metric-badge-container">
                    <div class="metric-badge">
                        <div class="metric-val {h_class}">{analysis.get("hook_score", 0)}%</div>
                        <div class="metric-label">Hook Strength</div>
                    </div>
                    <div class="metric-badge">
                        <div class="metric-val {r_class}">{analysis.get("readability_score", 0)}%</div>
                        <div class="metric-label">Readability</div>
                    </div>
                    <div class="metric-badge">
                        <div class="metric-val {e_class}">{analysis.get("engagement_score", 0)}%</div>
                        <div class="metric-label">Engagement Potential</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Feedback texts
                st.markdown("#### 🔍 Optimizations Breakdown")
                st.markdown(f"🪝 **Hook Feedback:** {analysis.get('hook_feedback', '')}")
                st.markdown(f"📱 **Readability & Formatting:** {analysis.get('readability_feedback', '')}")
                st.markdown(f"🎯 **Engagement & Call-to-Action:** {analysis.get('engagement_feedback', '')}")
            else:
                st.info("Metrics not available yet. Generate a post to run the performance review!")
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 4: RAG STYLE SOURCES ---
        with tab_rag_info:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("### 🧠 Retrieved RAG Style References")
            st.markdown("<small style='color: #94A3B8;'>These are the two highest-scoring templates or uploaded chunks retrieved from our custom vector database matching your topic. They guided the voice, styling, and visual structure of your generated post.</small>", unsafe_allow_html=True)
            st.markdown("---")
            
            active_refs = st.session_state.get("active_references", [])
            if active_refs:
                for i, ref in enumerate(active_refs):
                    st.markdown(f"#### 🔗 Reference {i+1}: {ref.get('name', 'Custom Item')}")
                    st.markdown(f"**Style Description:** {ref.get('description', '')}")
                    with st.expander("View Reference Post Content"):
                        st.code(ref.get("text", ""), language="text")
                    if ref.get("prompt_guidelines"):
                        st.info(f"**Guided Instruction:** {ref.get('prompt_guidelines')}")
                    st.markdown("---")
            else:
                st.info("No style references loaded for this generation cycle.")
            st.markdown('</div>', unsafe_allow_html=True)
