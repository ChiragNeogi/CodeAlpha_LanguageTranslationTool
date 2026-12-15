import streamlit as st
from deep_translator import MyMemoryTranslator, GoogleTranslator
from gtts import gTTS
import io

st.set_page_config(page_title="AI Language Translator", page_icon="🌐")
st.title("🌐 Language Translation Tool")

# Language codes compatible with both MyMemory and Google
LANGUAGES = {
    "English": ("en-GB", "en"),
    "Hindi": ("hi-IN", "hi"),
    "Bengali": ("bn-IN", "bn"),
    "Spanish": ("es-ES", "es"),
    "French": ("fr-FR", "fr"),
    "German": ("de-DE", "de"),
    "Japanese": ("ja-JP", "ja"),
    "Korean": ("ko-KR", "ko"),
}

col1, col2 = st.columns(2)
with col1:
    source_lang = st.selectbox("Source Language", list(LANGUAGES.keys()), index=0)
with col2:
    target_lang = st.selectbox("Target Language", list(LANGUAGES.keys()), index=2)

input_text = st.text_area("Enter text to translate:", height=150, placeholder="Type something here...")

if st.button("Translate", type="primary"):
    if input_text.strip():
        try:
            mm_src, g_src = LANGUAGES[source_lang]
            mm_tgt, g_tgt = LANGUAGES[target_lang]

            # Try MyMemory first (avoids Google IP rate limits), fallback to Google
            try:
                translated = MyMemoryTranslator(source=mm_src, target=mm_tgt).translate(input_text)
            except Exception:
                translated = GoogleTranslator(source=g_src, target=g_tgt).translate(input_text)

            st.subheader("Translated Text:")
            st.code(translated, language=None)

            # Text-to-Speech audio output
            tts = gTTS(text=translated, lang=g_tgt)
            audio_fp = io.BytesIO()
            tts.write_to_fp(audio_fp)
            audio_fp.seek(0)
            st.audio(audio_fp, format="audio/mp3")

        except Exception as e:
            st.error(f"Translation error: {e}")
    else:
        st.warning("Please enter some text first.")
