memory_store = {}

def get_memory(user_id):
    return memory_store.get(user_id, [])

def update_memory(user_id, message, reply):
    if user_id not in memory_store:
        memory_store[user_id] = []

    memory_store[user_id].append({"role": "user", "content": message})
    memory_store[user_id].append({"role": "assistant", "content": reply})

    # keep last 6 messages only
    memory_store[user_id] = memory_store[user_id][-6:]