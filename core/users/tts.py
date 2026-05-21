from gtts import gTTS

def generate_voice_intro(text: str, output_path: str) -> None:
    """
    Generates English TTS mp3 from text.
    """
    safe_text = (text or "").strip()
    if not safe_text:
        safe_text = "Hello. This is my portfolio introduction."
    # gTTS will use internet
    tts = gTTS(safe_text, lang="en")
    tts.save(output_path)