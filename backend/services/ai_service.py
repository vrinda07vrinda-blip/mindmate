import requests
from services.memory import get_memory, update_memory

API_KEY = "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"

def fallback_reply(message):
    msg = message.lower()

    if "exam" in msg or "marks" in msg:
        return "That sounds really disappointing… but one result doesn’t define you. Let’s improve step by step 📚"

    if "sad" in msg or "bad" in msg:
        return "I’m really sorry you're feeling this way 💙 Want to share more?"

    return "I’m here for you 💙"


def get_ai_reply(user_id, message, emotion):
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # 🧠 MEMORY CONTEXT
    history = get_memory(user_id)

    system_prompt = """
You are MindMate — a deeply empathetic AI companion.

Talk like a real caring human:
- Understand emotions
- Be warm and natural
- Give thoughtful replies
- Avoid robotic phrases

Always:
1. Acknowledge feeling
2. Reflect situation
3. Give gentle guidance
"""

    messages = [{"role": "system", "content": system_prompt}] + history
    messages.append({"role": "user", "content": message})

    data = {
        "model": "mistralai/mistral-7b-instruct",
        "messages": messages
    }

    try:
        res = requests.post(url, headers=headers, json=data)

        if res.status_code == 200:
            reply = res.json()["choices"][0]["message"]["content"]

            update_memory(user_id, message, reply)
            return reply

        else:
            print(res.text)
            return fallback_reply(message)

    except Exception as e:
        print("ERROR:", e)
        return fallback_reply(message)