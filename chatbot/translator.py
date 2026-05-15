"""Multi-language translation (English / Hindi)."""
from typing import Optional

LANG_MAP = {"English": "en", "Hindi": "hi"}


def translate(text: str, target: str = "en", source: str = "auto") -> str:
    """Translate text using deep-translator. Returns original on failure."""
    if not text or not text.strip():
        return text
    if target == source:
        return text
    try:
        from deep_translator import GoogleTranslator
        return GoogleTranslator(source=source, target=target).translate(text)
    except Exception as e:
        print(f"[translator] Failed: {e}")
        return text


def to_lang_code(language_name: str) -> str:
    return LANG_MAP.get(language_name, "en")
