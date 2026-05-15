"""Speech-to-Text and Text-to-Speech helpers (best-effort, optional)."""
from typing import Optional


def speech_to_text(timeout: int = 5) -> Optional[str]:
    """Capture mic input and return recognized text. Returns None on failure."""
    try:
        import speech_recognition as sr
    except ImportError:
        return None
    r = sr.Recognizer()
    try:
        with sr.Microphone() as src:
            r.adjust_for_ambient_noise(src, duration=0.5)
            audio = r.listen(src, timeout=timeout, phrase_time_limit=10)
        return r.recognize_google(audio)
    except Exception as e:
        print(f"[speech] STT failed: {e}")
        return None


def text_to_speech(text: str) -> bool:
    """Speak text via pyttsx3. Returns True on success."""
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        return True
    except Exception as e:
        print(f"[speech] TTS failed: {e}")
        return False
