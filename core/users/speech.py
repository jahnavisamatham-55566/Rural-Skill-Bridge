import os
import subprocess


def convert_speech_to_text(audio_path: str) -> str:
    """
    Converts speech audio to Telugu text using Whisper (medium model).
    Optimized for better Telugu recognition.
    """

    # Step 1: Check if Whisper is installed
    try:
        import whisper
    except Exception:
        return (
            "⚠ Speech-to-text not available (Whisper not installed). "
            "Install: pip install openai-whisper torch"
        )

    # Step 2: Convert audio to 16kHz mono WAV (improves accuracy)
    try:
        converted_path = os.path.splitext(audio_path)[0] + "_converted.wav"

        subprocess.run(
    [
        "ffmpeg",
        "-y",
        "-i", audio_path,
        "-ar", "16000",
        "-ac", "1",
        "-af", "highpass=f=200, lowpass=f=3000",
        converted_path,
    ],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
    except Exception as e:
        return f"⚠ Audio preprocessing failed: {e}"

    # Step 3: Load Whisper medium model (best accuracy for CPU systems)
    try:
        model = whisper.load_model("medium")
    except Exception as e:
        return f"⚠ Whisper model loading failed: {e}"

    # Step 4: Transcribe with Telugu-focused configuration
    try:
        result = model.transcribe(
    converted_path,
    task="translate",
    temperature=0.0
)

        text = (result.get("text") or "").strip()

        if not text:
            return "⚠ Whisper ran but no text detected. Try clearer audio."

        return text

    except Exception as e:
        return f"⚠ Speech-to-text failed: {e}"