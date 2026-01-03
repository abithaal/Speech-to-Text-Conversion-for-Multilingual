from gtts import gTTS

text = """This is a one-minute sample audio for testing your speech to text
and translation application. The purpose of this recording is to verify that
Whisper, Google Translate, and gTTS are working together correctly.
You should hear this paragraph converted to speech, then transcribed and translated
in your application. This message repeats several times to make the clip
about one minute long. This is a one-minute sample audio for testing..."""

tts = gTTS(text=text, lang="en")
tts.save("sample_1min.mp3")
print("✅ Audio saved as sample_1min.mp3")
