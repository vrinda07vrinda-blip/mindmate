from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import requests
import time

app = Flask(__name__)
CORS(app)

# 🔗 MongoDB
client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["mind"]

users_collection = db["users"]
chat_collection = db["chats"]

# 🔑 REPLACE WITH NEW KEY (REGENERATE THIS)
API_KEY = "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"


# 🧠 EMOTION DETECTION
def detect_emotion(text):
    text = text.lower()
    if any(w in text for w in ["sad", "bad", "low", "depressed"]):
        return "Sad"
    if any(w in text for w in ["angry", "frustrated"]):
        return "Angry"
    if any(w in text for w in ["happy", "great", "good"]):
        return "Happy"
    return "Neutral"


# 🤖 SMART FALLBACK
def fallback_reply(message):
    msg = message.lower()

    if "happy" in msg:
        return "That’s nice to hear 😊 what made you feel that way?"

    if "sad" in msg or "bad" in msg:
        return "That sounds tough… do you want to talk about what’s going on?"

    if "hello" in msg or "heyy" in msg:
        return "Heyy 😊 how are you feeling today?"

    return "Tell me more about what's on your mind."


# 🤖 AI RESPONSE (FIXED)
def get_ai_reply(message, emotion):
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",

        # 🔥 REQUIRED FOR OPENROUTER
        "HTTP-Referer": "http://localhost:3000",
        "X-Title": "MindMate"
    }

    system_prompt = """
You are a supportive, emotionally intelligent AI.

Rules:
- Respond naturally
- Do NOT repeat the user's sentence
- Avoid generic replies
- Be empathetic and helpful
"""

    data = {
    "model": "meta-llama/llama-3-8b-instruct",
    "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message}
    ],
    "temperature": 0.7
}

    try:
        res = requests.post(url, headers=headers, json=data, timeout=10)

        print("\n🔍 STATUS:", res.status_code)
        print("🔍 RESPONSE:", res.text)

        if res.status_code == 200:
            result = res.json()

            reply = result.get("choices", [{}])[0].get("message", {}).get("content", "")

            if reply.strip():
                return reply.strip()

        return fallback_reply(message)

    except Exception as e:
        print("❌ ERROR:", e)
        return fallback_reply(message)


# 🏠 TEST
@app.route("/")
def home():
    return "Backend running ✅"


# 🔐 REGISTER
@app.route("/history", methods=["GET"])
def history():
    user = request.args.get("user")

    chats = list(chat_collection.find({"user": user}).sort("timestamp", 1))

    for c in chats:
        c["_id"] = str(c["_id"])

    return jsonify(chats)


# 🔑 LOGIN
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    user = users_collection.find_one({
        "email": email,
        "password": password
    })

    if user:
        return jsonify({"status": "success"})
    return jsonify({"status": "fail"})


# 💬 CHAT
@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        message = data.get("message", "").strip()

        if not message:
            return jsonify({"reply": "Empty message ❌"}), 400

        emotion = detect_emotion(message)
        reply = get_ai_reply(message, emotion)

        chat_collection.insert_one({
            "message": message,
            "reply": reply,
            "emotion": emotion,
            "timestamp": time.time()
        })

        return jsonify({
            "reply": reply,
            "emotion": emotion
        })

    except Exception as e:
        print("CHAT ERROR:", e)
        return jsonify({"reply": "Server error ❌"}), 500


# 🚀 RUN
if __name__ == "__main__":
    app.run(debug=True)