import librosa
import soundfile as sf

def preprocess_audio(input_file, target_sr=16000):
    """Resample and save the audio for deep learning model compatibility."""
    y, sr = librosa.load(input_file, sr=target_sr)
    sf.write("processed_audio.wav", y, target_sr)
    print("✅ Audio preprocessed to 16kHz.")
    return "processed_audio.wav"
