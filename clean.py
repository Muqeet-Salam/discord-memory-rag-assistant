import json

with open("messages.json", "r") as f:
    messages = json.load(f)

cleaned = []

for msg in messages:
    text = msg["Contents"].strip()
    if not text:
        continue
    cleaned.append({
        "id": msg["ID"],
        "timestamp": msg["Timestamp"],
        "text": text
    })
with open("cleaned.json", "w") as f:
    json.dump(cleaned[::-1], f, indent=2)

print(cleaned[:10])