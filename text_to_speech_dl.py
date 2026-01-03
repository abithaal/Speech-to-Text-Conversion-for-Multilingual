from gtts import gTTS
from playsound import playsound
import tempfile, uuid, time, os

def text_to_speech_safe(text, lang_code="en"):
    if not text.strip():
        return
    # Validate language
    from gtts.lang import tts_langs
    if lang_code not in tts_langs():
        lang_code = "en"

    # Temp file
    temp_file = os.path.join(tempfile.gettempdir(), f"tts_{uuid.uuid4().hex}.mp3")

    # Generate TTS
    tts = gTTS(text=text, lang=lang_code)
    tts.save(temp_file)

    # Play audio
    try:
        playsound(temp_file)
    except Exception as e:
        print(f"⚠️ Audio playback error: {e}")
        # If playback failed, we can fallback to opening default player
        os.startfile(temp_file)  # opens Windows default media player

    # Cleanup after a short delay to ensure playback released the file
    time.sleep(1)
    try:
        os.remove(temp_file)
    except PermissionError:
        pass
