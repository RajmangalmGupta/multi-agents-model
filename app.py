import streamlit as st
import time
import logging
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
def load_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

    /* ── Reset & base ── */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: #e8e4dc;
    }

    .stApp {
        background: #0a0a0f;
        background-image:
            radial-gradient(ellipse 80% 50% at 20% -10%, rgba(255,140,50,0.12) 0%, transparent 60%),
            radial-gradient(ellipse 60% 40% at 80% 110%, rgba(255,80,30,0.08) 0%, transparent 55%);
    }

    /* ── Hide default streamlit chrome ── */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

    /* ── Hero header ── */
    .hero {
        text-align: center;
        padding: 3.5rem 0 2.5rem;
        position: relative;
    }
    .hero-eyebrow {
        font-family: 'DM Mono', monospace;
        font-size: 0.7rem;
        font-weight: 500;
        letter-spacing: 0.25em;
        text-transform: uppercase;
        color: #ff8c32;
        margin-bottom: 1rem;
        opacity: 0.9;
    }
    .hero h1 {
        font-family: 'Syne', sans-serif;
        font-size: clamp(2.8rem, 6vw, 5rem);
        font-weight: 800;
        line-height: 1.0;
        letter-spacing: -0.03em;
        color: #f0ebe0;
        margin: 0 0 1rem;
    }
    .hero h1 span {
        color: #ff8c32;
    }
    .hero-sub {
        font-size: 1.05rem;
        font-weight: 300;
        color: #a09890;
        max-width: 520px;
        margin: 0 auto;
        line-height: 1.65;
    }

    /* ── Divider ── */
    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,140,50,0.3), transparent);
        margin: 2rem 0;
    }

    /* ── Input card ── */
    .input-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,140,50,0.15);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        backdrop-filter: blur(8px);
    }

    /* ── Streamlit input overrides ── */
    .stTextInput > div > div > input {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,140,50,0.25) !important;
        border-radius: 10px !important;
        color: #f0ebe0 !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 1rem !important;
        padding: 0.75rem 1rem !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #ff8c32 !important;
        box-shadow: 0 0 0 3px rgba(255,140,50,0.12) !important;
    }
    .stTextInput > label {
        font-family: 'DM Mono', monospace !important;
        font-size: 0.72rem !important;
        letter-spacing: 0.15em !important;
        text-transform: uppercase !important;
        color: #ff8c32 !important;
        font-weight: 500 !important;
    }

    /* ── Button ── */
    .stButton > button, form button {
        background: linear-gradient(135deg, #ff8c32 0%, #ff5a1a 100%) !important;
        color: #0a0a0f !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.04em !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 0.7rem 2.2rem !important;
        cursor: pointer !important;
        transition: transform 0.15s, box-shadow 0.15s, opacity 0.15s !important;
        box-shadow: 0 4px 20px rgba(255,140,50,0.3) !important;
        width: 100%;
    }
    .stButton > button:hover, form button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 28px rgba(255,140,50,0.4) !important;
        opacity: 0.95 !important;
    }
    .stButton > button:active, form button:active {
        transform: translateY(0) !important;
    }

    /* ── Pipeline step cards ── */
    .step-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 14px;
        padding: 1.5rem 1.8rem;
        margin-bottom: 1.2rem;
        position: relative;
        overflow: hidden;
        transition: border-color 0.3s;
    }
    .step-card.active {
        border-color: rgba(255,140,50,0.4);
        background: rgba(255,140,50,0.04);
    }
    .step-card.done {
        border-color: rgba(80,200,120,0.3);
        background: rgba(80,200,120,0.03);
    }
    .step-card.error {
        border-color: rgba(255,80,80,0.3);
        background: rgba(255,80,80,0.03);
    }
    .step-card::before {
        content: '';
        position: absolute;
        left: 0; top: 0; bottom: 0;
        width: 3px;
        border-radius: 14px 0 0 14px;
        background: rgba(255,255,255,0.05);
        transition: background 0.3s;
    }
    .step-card.active::before { background: #ff8c32; }
    .step-card.done::before   { background: #50c878; }
    .step-card.error::before  { background: #ff5050; }

    .step-header {
        display: flex;
        align-items: center;
        gap: 0.8rem;
        margin-bottom: 0.3rem;
    }
    .step-num {
        font-family: 'DM Mono', monospace;
        font-size: 0.68rem;
        font-weight: 500;
        letter-spacing: 0.15em;
        color: #ff8c32;
        opacity: 0.7;
    }
    .step-title {
        font-family: 'Syne', sans-serif;
        font-size: 0.95rem;
        font-weight: 700;
        color: #f0ebe0;
    }
    .step-status {
        margin-left: auto;
        font-family: 'DM Mono', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.1em;
    }
    .status-waiting  { color: #555; }
    .status-running  { color: #ff8c32; }
    .status-done     { color: #50c878; }
    .status-error    { color: #ff5050; }

    /* ── Result panels ── */
    .result-panel {
        background: rgba(255,255,255,0.025);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 14px;
        padding: 1.8rem 2rem;
        margin-top: 1rem;
        margin-bottom: 1.5rem;
    }
    .result-panel-title {
        font-family: 'DM Mono', monospace;
        font-size: 0.7rem;
        font-weight: 500;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: #ff8c32;
        margin-bottom: 1rem;
        padding-bottom: 0.7rem;
        border-bottom: 1px solid rgba(255,140,50,0.15);
    }
    .result-content {
        font-size: 0.92rem;
        line-height: 1.8;
        color: #cdc8bf;
        white-space: pre-wrap;
        font-family: 'DM Sans', sans-serif;
    }

    /* ── Report & feedback panels ── */
    .report-panel {
        background: rgba(255,255,255,0.025);
        border: 1px solid rgba(255,140,50,0.2);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-top: 1rem;
    }
    .feedback-panel {
        background: rgba(255,255,255,0.025);
        border: 1px solid rgba(80,200,120,0.2);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-top: 1rem;
    }
    .panel-label {
        font-family: 'DM Mono', monospace;
        font-size: 0.7rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        margin-bottom: 1.2rem;
        padding-bottom: 0.7rem;
    }
    .panel-label.orange {
        color: #ff8c32;
        border-bottom: 1px solid rgba(255,140,50,0.15);
    }
    .panel-label.green {
        color: #50c878;
        border-bottom: 1px solid rgba(80,200,120,0.15);
    }

    /* ── Progress text ── */
    .stSpinner > div { color: #ff8c32 !important; }

    /* ── Expander ── */
    details summary {
        font-family: 'DM Mono', monospace !important;
        font-size: 0.75rem !important;
        color: #a09890 !important;
        letter-spacing: 0.1em !important;
        cursor: pointer;
    }

    /* ── Section heading ── */
    .section-heading {
        font-family: 'Syne', sans-serif;
        font-size: 1.3rem;
        font-weight: 700;
        color: #f0ebe0;
        margin: 2rem 0 1rem;
    }

    /* ── Toast-style notice ── */
    .notice {
        font-family: 'DM Mono', monospace;
        font-size: 0.72rem;
        color: #605850;
        text-align: center;
        margin-top: 3rem;
        letter-spacing: 0.08em;
    }
    </style>
    """, unsafe_allow_html=True)


# Load the CSS styles
load_css()


# ── Caching resources ──────────────────────────────────────────────────────────
@st.cache_resource
def get_search_agent():
    return build_search_agent()

@st.cache_resource
def get_reader_agent():
    return build_reader_agent()


# ── Helper: generate step card HTML ───────────────────────────────────────────
def get_step_card_html(num: str, title: str, state: str, desc: str = "") -> str:
    status_map = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done":    ("✓ DONE",   "status-done"),
        "error":   ("✗ ERROR",  "status-error"),
    }
    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done", "error": "error"}.get(state, "")
    
    desc_html = f"<div style='font-size:0.82rem;color:#706860;margin-top:0.3rem;'>{desc}</div>" if desc else ""
    
    return f"""
    <div class="step-card {card_cls}">
        <div class="step-header">
            <span class="step-num">{num}</span>
            <span class="step-title">{title}</span>
            <span class="step-status {cls}">{label}</span>
        </div>
        {desc_html}
    </div>
    """


# ── Session state init ────────────────────────────────────────────────────────
if "results" not in st.session_state:
    st.session_state.results = {}
if "pipeline_state" not in st.session_state:
    st.session_state.pipeline_state = {
        "search": "waiting",
        "reader": "waiting",
        "writer": "waiting",
        "critic": "waiting"
    }
if "is_running" not in st.session_state:
    st.session_state.is_running = False
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <h1>Research<span>Mind</span></h1>
    <p class="hero-sub">
        Four specialized AI agents collaborate — searching, scraping, writing,
        and critiquing — to deliver a polished research report on any topic.
    </p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)


# ── Layout: input left, pipeline right ───────────────────────────────────────
col_input, col_spacer, col_pipeline = st.columns([5, 0.5, 4])

with col_input:
    st.markdown('<div class="input-card">', unsafe_allow_html=True)
    
    # Form prevents page reload on hitting 'Enter' in text input
    with st.form(key="research_form", border=False):
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g. Quantum computing breakthroughs in 2025",
            key="topic_field",
            label_visibility="visible",
        )
        run_btn = st.form_submit_button("⚡  Run Research Pipeline", use_container_width=True)
        
        if run_btn:
            if not topic.strip():
                st.warning("Please enter a research topic first.")
            else:
                st.session_state.topic_input = topic
                st.session_state.results = {}
                st.session_state.pipeline_state = {k: "waiting" for k in st.session_state.pipeline_state}
                st.session_state.is_running = True
                
    st.markdown('</div>', unsafe_allow_html=True)

    # Example chips
    st.markdown("""
    <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1.5rem;">
        <span style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#605850;letter-spacing:0.1em;align-self:center;">TRY →</span>
    """, unsafe_allow_html=True)
    examples = ["LLM agents 2025", "CRISPR gene editing", "Fusion energy progress"]
    for ex in examples:
        st.markdown(f"""
        <span style="
            background:rgba(255,255,255,0.04);
            border:1px solid rgba(255,255,255,0.08);
            border-radius:6px;
            padding:0.25rem 0.7rem;
            font-size:0.75rem;
            color:#a09890;
            font-family:'DM Sans',sans-serif;
            cursor:default;
        ">{ex}</span>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)

    # UI placeholders for dynamic real-time updates
    ph_search = st.empty()
    ph_reader = st.empty()
    ph_writer = st.empty()
    ph_critic = st.empty()

    def update_pipeline_ui():
        state = st.session_state.pipeline_state
        ph_search.markdown(get_step_card_html("01", "Search Agent", state["search"], "Gathers recent web information"), unsafe_allow_html=True)
        ph_reader.markdown(get_step_card_html("02", "Reader Agent", state["reader"], "Scrapes & extracts deep content"), unsafe_allow_html=True)
        ph_writer.markdown(get_step_card_html("03", "Writer Chain", state["writer"], "Drafts the full research report"), unsafe_allow_html=True)
        ph_critic.markdown(get_step_card_html("04", "Critic Chain", state["critic"], "Reviews & scores the report"), unsafe_allow_html=True)

    update_pipeline_ui()


# ── Run pipeline (Execution Logic) ────────────────────────────────────────────
if st.session_state.is_running:
    topic_val = st.session_state.topic_input
    results = {}
    
    try:
        # ── Step 1: Search ──
        st.session_state.pipeline_state["search"] = "running"
        update_pipeline_ui()
        with st.spinner("🔍  Search Agent is working…"):
            search_agent = get_search_agent()
            sr = search_agent.invoke({
                "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
            })
            results["search"] = sr["messages"][-1].content
        st.session_state.pipeline_state["search"] = "done"
        update_pipeline_ui()

        # ── Step 2: Reader ──
        st.session_state.pipeline_state["reader"] = "running"
        update_pipeline_ui()
        with st.spinner("📄  Reader Agent is scraping top resources…"):
            reader_agent = get_reader_agent()
            rr = reader_agent.invoke({
                "messages": [("user",
                    f"Based on the following search results about '{topic_val}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{results['search'][:800]}"
                )]
            })
            results["reader"] = rr["messages"][-1].content
        st.session_state.pipeline_state["reader"] = "done"
        update_pipeline_ui()

        # ── Step 3: Writer ──
        st.session_state.pipeline_state["writer"] = "running"
        update_pipeline_ui()
        with st.spinner("✍️  Writer is drafting the report…"):
            research_combined = (
                f"SEARCH RESULTS:\n{results['search']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
            )
            results["writer"] = writer_chain.invoke({
                "topic": topic_val,
                "research": research_combined
            })
        st.session_state.pipeline_state["writer"] = "done"
        update_pipeline_ui()

        # ── Step 4: Critic ──
        st.session_state.pipeline_state["critic"] = "running"
        update_pipeline_ui()
        with st.spinner("🧐  Critic is reviewing the report…"):
            results["critic"] = critic_chain.invoke({
                "report": results["writer"]
            })
        st.session_state.pipeline_state["critic"] = "done"
        update_pipeline_ui()
        
        # Finish
        st.session_state.results = results
        st.toast("✅ Research pipeline completed successfully!", icon="🎉")

    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}", exc_info=True)
        st.error(f"⚠️ An error occurred during execution: {e}")
        # Mark the currently running step as error
        for step, state in st.session_state.pipeline_state.items():
            if state == "running":
                st.session_state.pipeline_state[step] = "error"
        update_pipeline_ui()
        
    finally:
        st.session_state.is_running = False


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

    # Raw outputs in expanders
    if "search" in r:
        with st.expander("🔍 Search Results (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Search Agent Output</div>'
                        f'<div class="result-content">{r["search"]}</div></div>', unsafe_allow_html=True)

    if "reader" in r:
        with st.expander("📄 Scraped Content (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Reader Agent Output</div>'
                        f'<div class="result-content">{r["reader"]}</div></div>', unsafe_allow_html=True)

    # Final report
    if "writer" in r:
        st.markdown("""
        <div class="report-panel">
            <div class="panel-label orange">📝 Final Research Report</div>
        """, unsafe_allow_html=True)
        st.markdown(r["writer"])
        st.markdown("</div>", unsafe_allow_html=True)

        # Download
        st.download_button(
            label="⬇  Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )

    # Critic feedback
    if "critic" in r:
        st.markdown("""
        <div class="feedback-panel">
            <div class="panel-label green">🧐 Critic Feedback</div>
        """, unsafe_allow_html=True)
        st.markdown(r["critic"])
        st.markdown("</div>", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="notice">
    ResearchMind · Powered by LangChain multi-agent pipeline · Built with Streamlit
</div>
""", unsafe_allow_html=True)