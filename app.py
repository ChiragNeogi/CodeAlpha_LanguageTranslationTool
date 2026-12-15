import io
import streamlit as st
from deep_translator import GoogleTranslator, MyMemoryTranslator
from gtts import gTTS

# --- Page Configuration ---
st.set_page_config(
    page_title="Neural Language Translator • CodeAlpha",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Studio Dark Glassmorphism CSS ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at 15% 15%, #111827 0%, #090d16 55%, #05070c 100%);
        color: #f1f5f9;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    @keyframes pulse-glow {
        0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7); }
        70% { box-shadow: 0 0 0 8px rgba(52, 211, 153, 0); }
        100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
    }
    .live-dot {
        display: inline-block;
        width: 9px;
        height: 9px;
        background-color: #34d399;
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse-glow 2s infinite;
    }

    .hero-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.75) 0%, rgba(15, 23, 42, 0.92) 100%);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 20px;
        padding: 1.75rem 2.2rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 20px 45px -15px rgba(0, 0, 0, 0.6);
        position: relative;
        overflow: hidden;
    }
    .hero-card::before {
        content: "";
        position: absolute;
        top: -50%;
        right: -10%;
        width: 320px;
        height: 320px;
        background: radial-gradient(circle, rgba(56, 189, 248, 0.18) 0%, transparent 70%);
        pointer-events: none;
    }
    .hero-pill {
        display: inline-flex;
        align-items: center;
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.35);
        color: #38bdf8;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        margin-bottom: 0.75rem;
    }
    .hero-title {
        font-size: 2.15rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #cbd5e1 55%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.2;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 0.96rem;
        margin-top: 0.5rem;
        margin-bottom: 0;
    }

    .glass-panel {
        background: rgba(15, 23, 42, 0.65);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 16px;
        padding: 1.15rem 1.3rem;
        margin-bottom: 1rem;
    }
    .panel-label {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #38bdf8;
        margin-bottom: 0.45rem;
    }
    .engine-badge {
        display: inline-block;
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    div.stButton > button {
        background: rgba(30, 41, 59, 0.75);
        color: #e2e8f0;
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 0.55rem 0.9rem;
        font-size: 0.85rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        background: rgba(56, 189, 248, 0.16);
        border-color: #38bdf8;
        color: #ffffff;
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(56, 189, 248, 0.15);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Supported Languages (MyMemory Locale, Google/gTTS Code) ---
LANGUAGES = {
    "English": ("en-GB", "en"),
    "Bengali": ("bn-IN", "bn"),
    "Hindi": ("hi-IN", "hi"),
    "Spanish": ("es-ES", "es"),
    "French": ("fr-FR", "fr"),
    "German": ("de-DE", "de"),
    "Italian": ("it-IT", "it"),
    "Portuguese": ("pt-PT", "pt"),
    "Russian": ("ru-RU", "ru"),
    "Japanese": ("ja-JP", "ja"),
    "Korean": ("ko-KR", "ko"),
    "Chinese (Simplified)": ("zh-CN", "zh-CN"),
    "Arabic": ("ar-SA", "ar"),
    "Turkish": ("tr-TR", "tr"),
    "Tamil": ("ta-IN", "ta"),
    "Telugu": ("te-IN", "te"),
}

LANG_NAMES = list(LANGUAGES.keys())

# --- Session State ---
if "src_lang" not in st.session_state:
    st.session_state.src_lang = "English"
if "tgt_lang" not in st.session_state:
    st.session_state.tgt_lang = "Bengali"
if "source_text" not in st.session_state:
    st.session_state.source_text = ""
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "history" not in st.session_state:
    st.session_state.history = []

def translate_text(text: str, src_name: str, tgt_name: str):
    if src_name == tgt_name:
        return text, "Direct Pass-Through (Same Language)", LANGUAGES[tgt_name][1]

    mm_src, g_src = LANGUAGES[src_name]
    mm_tgt, g_tgt = LANGUAGES[tgt_name]

    try:
        translated = MyMemoryTranslator(source=mm_src, target=mm_tgt).translate(text)
        engine_used = "MyMemory Neural API"
    except Exception:
        translated = GoogleTranslator(source=g_src, target=g_tgt).translate(text)
        engine_used = "Google Translate API (Fallback)"

    return translated, engine_used, g_tgt

def generate_tts_audio(text: str, lang_code: str):
    tts = gTTS(text=text, lang=lang_code)
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    return audio_fp.read()

# --- Sidebar: Quick Phrases & Session History ---
with st.sidebar:
    st.markdown("## ⚡ Quick Sample Phrases")
    samples = [
        "Hello! Welcome to my Artificial Intelligence internship project.",
        "Artificial intelligence is transforming modern software engineering.",
        "Can you please tell me where the nearest metro station is?",
        "Thank you for reviewing my CodeAlpha portfolio project!",
    ]
    for idx, sample in enumerate(samples):
        if st.button(f"📝 {sample[:42]}...", key=f"sample_{idx}", use_container_width=True):
            st.session_state.source_text = sample
            st.rerun()

    st.divider()
    st.markdown(f"## 🕒 Recent Translations ({len(st.session_state.history)})")
    if not st.session_state.history:
        st.caption("Your session translation history will appear here.")
    else:
        for item in reversed(st.session_state.history[-5:]):
            st.markdown(
                f"""
                <div class="glass-panel" style="padding:0.75rem 0.9rem; margin-bottom:0.6rem;">
                    <div style="font-size:0.72rem; color:#38bdf8; font-weight:700;">
                        {item['src']} → {item['tgt']}
                    </div>
                    <div style="font-size:0.82rem; color:#cbd5e1; margin-top:0.25rem;">
                        {item['original'][:55]}{'...' if len(item['original']) > 55 else ''}
                    </div>
                    <div style="font-size:0.85rem; color:#ffffff; font-weight:600; margin-top:0.2rem;">
                        {item['translated'][:65]}{'...' if len(item['translated']) > 65 else ''}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.last_result = None
            st.rerun()

# --- Hero Banner ---
st.markdown(
    f"""
    <div class="hero-card">
        <div class="hero-pill"><span class="live-dot"></span>CodeAlpha AI Internship • Task 1 Translation Studio</div>
        <h1 class="hero-title">🌐 Neural Language Translation & Speech Studio</h1>
        <p class="hero-sub">Real-time multilingual text translation across {len(LANGUAGES)} languages with dual-API resilience, one-click clipboard copy, and Neural Text-to-Speech synthesis.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Language Selector Bar with Swap Button ---
sel_col1, swap_col, sel_col2 = st.columns([5, 1, 5])

with sel_col1:
    st.session_state.src_lang = st.selectbox(
        "Source Language",
        LANG_NAMES,
        index=LANG_NAMES.index(st.session_state.src_lang),
    )

with swap_col:
    st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
    if st.button("⇄", help="Swap Source and Target Languages", use_container_width=True):
        st.session_state.src_lang, st.session_state.tgt_lang = (
            st.session_state.tgt_lang,
            st.session_state.src_lang,
        )
        if st.session_state.last_result:
            st.session_state.source_text = st.session_state.last_result["translated"]
        st.rerun()

with sel_col2:
    st.session_state.tgt_lang = st.selectbox(
        "Target Language",
        LANG_NAMES,
        index=LANG_NAMES.index(st.session_state.tgt_lang),
    )

st.markdown("<br>", unsafe_allow_html=True)

# --- Split Workspace: Left = Input | Right = Translated Output + Audio ---
left_col, right_col = st.columns(2, gap="large")

with left_col:
    st.markdown(
        f'<div class="panel-label">Source Text ({st.session_state.src_lang})</div>',
        unsafe_allow_html=True,
    )
    input_text = st.text_area(
        "Source Input",
        value=st.session_state.source_text,
        height=200,
        placeholder="Type or paste text to translate...",
        label_visibility="collapsed",
    )
    st.session_state.source_text = input_text

    char_count = len(input_text)
    word_count = len(input_text.split()) if input_text.strip() else 0

    b_col1, b_col2, b_col3 = st.columns([2, 1, 1.5])
    with b_col1:
        translate_clicked = st.button("🚀 Translate Now", use_container_width=True)
    with b_col2:
        if st.button("Clear", use_container_width=True):
            st.session_state.source_text = ""
            st.session_state.last_result = None
            st.rerun()
    with b_col3:
        st.markdown(
            f"<div style='text-align:right; color:#94a3b8; font-size:0.82rem; padding-top:0.55rem;'>"
            f"{word_count} words • {char_count} chars</div>",
            unsafe_allow_html=True,
        )

if translate_clicked:
    if input_text.strip():
        with st.spinner("Translating & synthesizing speech..."):
            try:
                translated_text, engine, tts_code = translate_text(
                    input_text.strip(),
                    st.session_state.src_lang,
                    st.session_state.tgt_lang,
                )
                audio_bytes = None
                try:
                    audio_bytes = generate_tts_audio(translated_text, tts_code)
                except Exception:
                    audio_bytes = None

                result_obj = {
                    "src": st.session_state.src_lang,
                    "tgt": st.session_state.tgt_lang,
                    "original": input_text.strip(),
                    "translated": translated_text,
                    "engine": engine,
                    "audio": audio_bytes,
                }
                st.session_state.last_result = result_obj
                st.session_state.history.append(result_obj)
                st.rerun()
            except Exception as e:
                st.error(f"Translation failed: {e}")
    else:
        st.warning("Please enter some text on the left before clicking Translate.")

with right_col:
    st.markdown(
        f'<div class="panel-label">Translated Output ({st.session_state.tgt_lang})</div>',
        unsafe_allow_html=True,
    )
    res = st.session_state.last_result

    if res is None:
        st.markdown(
            """
            <div class="glass-panel" style="height: 200px; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center;">
                <div style="font-size:1.8rem; margin-bottom:0.4rem;">✨</div>
                <div style="color:#cbd5e1; font-weight:600; font-size:0.95rem;">Ready to Translate</div>
                <div style="color:#94a3b8; font-size:0.84rem; margin-top:0.25rem;">
                    Enter text on the left and click <b>Translate Now</b> to view the translation, copy button, and audio pronunciation.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div style="margin-bottom:0.5rem;"><span class="engine-badge">✓ {res["engine"]}</span></div>',
            unsafe_allow_html=True,
        )
        # Built-in one-click copy icon in top-right of st.code block
        st.code(res["translated"], language=None)

        if res["audio"]:
            st.markdown(
                '<div class="panel-label" style="margin-top:0.8rem;">🔊 Text-to-Speech Pronunciation</div>',
                unsafe_allow_html=True,
            )
            a_col1, a_col2 = st.columns([2.2, 1])
            with a_col1:
                st.audio(res["audio"], format="audio/mp3")
            with a_col2:
                st.download_button(
                    label="⬇️ Download MP3",
                    data=res["audio"],
                    file_name=f"translation_{res['tgt'].lower()}.mp3",
                    mime="audio/mp3",
                    use_container_width=True,
                )
