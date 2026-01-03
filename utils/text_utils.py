import re

def clean_text(text):
    """Clean text before passing to TTS."""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    return text.strip()
