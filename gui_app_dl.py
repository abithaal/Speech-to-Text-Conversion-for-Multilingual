import tkinter as tk
from tkinter import filedialog, messagebox
import os
import whisper
from gtts import gTTS
from gtts.lang import tts_langs
from googletrans import Translator
import tempfile
import uuid
import pygame
import time

# ---------------------- Load Models ----------------------
print("🔍 Loading Whisper model... Please wait...")

model = whisper.load_model("small")
translator = Translator()

# ---------------------- Functions ----------------------

def speech_to_text(file_path):
    try:
        result = model.transcribe(file_path)
        text = result["text"].strip()
        detected_lang = result["language"]
        return text, detected_lang
    except Exception as e:
        raise RuntimeError(f"Speech-to-text failed: {e}")

def translate_text(text, target_lang="en"):
    try:
        translated = translator.translate(text, dest=target_lang)
        return translated.text
    except Exception as e:
        raise RuntimeError(f"Translation failed: {e}")

def generate_tts(text, lang_code="en"):
    """Generate TTS and return temp file path."""
    if not text.strip():
        return None
    if lang_code not in tts_langs():
        lang_code = "en"
    temp_file = os.path.join(tempfile.gettempdir(), f"tts_{uuid.uuid4().hex}.mp3")
    tts = gTTS(text=text, lang=lang_code)
    tts.save(temp_file)
    return temp_file

# ---------------------- Audio Player Class ----------------------
class AudioPlayer:
    """Handles audio playback with pygame for one file."""
    def __init__(self, file_path):
        self.file_path = file_path
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=4096)
        self.sound = pygame.mixer.Sound(file_path)
        self.channel = None
        self.paused = False
        self.position = 0.0  # seconds

    def play_pause(self):
        if self.channel is None:
            self.channel = self.sound.play()
            self.paused = False
        elif self.paused:
            self.channel.unpause()
            self.paused = False
        else:
            self.channel.pause()
            self.paused = True

    def stop(self):
        if self.channel:
            self.channel.stop()
            self.channel = None
            self.paused = False

    def skip(self, seconds):
        if self.channel:
            # stop current channel
            self.channel.stop()
            # calculate new position
            self.position = max(0.0, self.position + seconds)
            self.channel = self.sound.play(start=self.position)
            self.paused = False

# ---------------------- GUI Application ----------------------
class SpeechTranslatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🌍 Deep Learning Speech Translator")
        self.root.geometry("1000x600")
        self.root.config(bg="#F8FAFC")

        tk.Label(root, text="🎙️ Speech Translator with Original & Translated Audio",
                 font=("Arial", 18, "bold"), bg="#F8FAFC", fg="#0F172A").pack(pady=10)

        tk.Button(root, text="🎧 Upload Audio File",
                  font=("Arial", 12), bg="#3B82F6", fg="white",
                  command=self.upload_audio).pack(pady=10)

        tk.Label(root, text="Target Language Code (en, ta, hi, fr):",
                 font=("Arial", 12, "bold"), bg="#F8FAFC").pack(pady=5)
        self.lang_entry = tk.Entry(root, width=10, font=("Arial", 12))
        self.lang_entry.insert(0, "en")
        self.lang_entry.pack(pady=5)

        # Container frame for original and translated
        self.container = tk.Frame(root, bg="#F8FAFC")
        self.container.pack(fill="both", expand=True, padx=10, pady=10)

        # Left frame: Original
        self.left_frame = tk.Frame(self.container, bg="#E0F2FE")
        self.left_frame.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(self.left_frame, text="Original Audio & Text",
                 font=("Arial", 14, "bold"), bg="#E0F2FE").pack(pady=5)

        self.original_text = tk.Text(self.left_frame, height=25, wrap="word", font=("Arial", 11))
        self.original_text.pack(fill="both", expand=True, padx=5, pady=5)

        # Original audio controls
        self.orig_controls = tk.Frame(self.left_frame, bg="#E0F2FE")
        self.orig_controls.pack(pady=5)
        tk.Button(self.orig_controls, text="-10s", command=lambda: self.skip_audio(-10, "orig")).pack(side="left", padx=5)
        tk.Button(self.orig_controls, text="Play/Pause", command=lambda: self.play_pause_audio("orig")).pack(side="left", padx=5)
        tk.Button(self.orig_controls, text="+10s", command=lambda: self.skip_audio(10, "orig")).pack(side="left", padx=5)

        # Right frame: Translated
        self.right_frame = tk.Frame(self.container, bg="#FEF3C7")
        self.right_frame.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(self.right_frame, text="Translated Audio & Text",
                 font=("Arial", 14, "bold"), bg="#FEF3C7").pack(pady=5)

        self.translated_text = tk.Text(self.right_frame, height=25, wrap="word", font=("Arial", 11))
        self.translated_text.pack(fill="both", expand=True, padx=5, pady=5)

        # Translated audio controls
        self.trans_controls = tk.Frame(self.right_frame, bg="#FEF3C7")
        self.trans_controls.pack(pady=5)
        tk.Button(self.trans_controls, text="-10s", command=lambda: self.skip_audio(-10, "trans")).pack(side="left", padx=5)
        tk.Button(self.trans_controls, text="Play/Pause", command=lambda: self.play_pause_audio("trans")).pack(side="left", padx=5)
        tk.Button(self.trans_controls, text="+10s", command=lambda: self.skip_audio(10, "trans")).pack(side="left", padx=5)

        # Audio players
        self.orig_player = None
        self.trans_player = None

        # Store temp files to cleanup
        self.temp_files = []

    # ---------------------- Event Handlers ----------------------
    def upload_audio(self):
        file_path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav *.mp3 *.flac")])
        if not file_path:
            return

        target_lang = self.lang_entry.get().strip().lower()
        self.original_text.delete(1.0, tk.END)
        self.translated_text.delete(1.0, tk.END)

        try:
            # Speech to text
            orig_text, detected_lang = speech_to_text(file_path)
            self.original_text.insert(tk.END, orig_text)

            # Translate
            trans_text = translate_text(orig_text, target_lang)
            self.translated_text.insert(tk.END, trans_text)

            # Original audio player
            self.orig_player = AudioPlayer(file_path)

            # Translated TTS
            trans_file = generate_tts(trans_text, target_lang)
            self.trans_player = AudioPlayer(trans_file)
            self.temp_files.append(trans_file)

            messagebox.showinfo("Success", f"✅ Translation ready! Original: {detected_lang} → {target_lang}")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def play_pause_audio(self, which):
        if which == "orig" and self.orig_player:
            self.orig_player.play_pause()
        elif which == "trans" and self.trans_player:
            self.trans_player.play_pause()

    def skip_audio(self, seconds, which):
        if which == "orig" and self.orig_player:
            self.orig_player.skip(seconds)
        elif which == "trans" and self.trans_player:
            self.trans_player.skip(seconds)

    def on_close(self):
        # Stop and cleanup
        if self.orig_player:
            self.orig_player.stop()
        if self.trans_player:
            self.trans_player.stop()
        for f in self.temp_files:
            try:
                os.remove(f)
            except:
                pass
        self.root.destroy()

# ---------------------- Run ----------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = SpeechTranslatorGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
