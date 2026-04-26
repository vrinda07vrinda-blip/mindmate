def detect_emotion(text):
    text = text.lower()

    if "not feeling good" in text or "sad" in text or "bad" in text:
        return "Sad"
    if "angry" in text:
        return "Angry"
    if "happy" in text:
        return "Happy"

    return "Neutral"