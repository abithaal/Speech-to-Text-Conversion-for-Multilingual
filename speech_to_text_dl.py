# speech_to_text_dl.py
import whisper
import os
import tempfile

def speech_to_text(audio_path: str):
    """
    Convert speech audio to text using Whisper (auto language detection).
    Returns: (transcribed_text, detected_language)
    """
    try:
        # Load Whisper model (you can change "small" to "tiny" or "base" for faster performance)
        model = whisper.load_model("small")

        # Create temp copy in supported format (.wav)
        temp_dir = tempfile.gettempdir()
        temp_wav = os.path.join(temp_dir, "input_temp.wav")

        # Convert to WAV using ffmpeg via whisper (auto handled)
        result = model.transcribe(audio_path)
        text = result["text"].strip()
        detected_lang = result.get("language", "unknown")

        return text, detected_lang

    except Exception as e:
        raise RuntimeError(f"Speech-to-text failed: {e}")
