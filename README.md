# Neural Language Translation & Speech Studio (`CodeAlpha_LanguageTranslationTool`)

A modern multilingual Language Translation and Text-to-Speech web application built with Python and Streamlit for Task 1 of the CodeAlpha Artificial Intelligence Internship.

## Features
- **16 Supported Languages:** Instant translation across English, Bengali, Hindi, Spanish, French, German, Japanese, Korean, Arabic, and more.
- **Dual-Engine Resilience:** Uses MyMemory Neural Translation API with automatic Google Translate fallback.
- **Interactive Studio UI:** Includes a one-click language swap button (`⇄`), quick sample phrases, live word/character counters, and session translation history.
- **Copy & Speech Synthesis:** Built-in one-click copy button alongside `gTTS` audio playback and downloadable MP3 output.

## How to Run
```bash
pip install -r requirements.txt
streamlit run app.py
