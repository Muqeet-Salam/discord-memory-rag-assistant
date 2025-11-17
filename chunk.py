from datetime import datetime
import json

with open("cleaned.json", "r", encoding="utf-8") as f:
    cleaned = json.load(f)

chunks = []
current_chunk = []

for msg in cleaned:

    ts = datetime.strptime(
        msg["timestamp"],
        "%Y-%m-%d %H:%M:%S"
    )

    if current_chunk:

        prev_ts = datetime.strptime(
            current_chunk[-1]["timestamp"],
            "%Y-%m-%d %H:%M:%S"
        )

        gap = (ts - prev_ts).total_seconds()

        if gap > 1800:
            chunks.append(current_chunk)
            current_chunk = []

    current_chunk.append(msg)


if current_chunk:
    chunks.append(current_chunk)

MAX_MESSAGES = 50

final_chunks = []

for chunk in chunks:

    if len(chunk) <= MAX_MESSAGES:
        final_chunks.append(chunk)
        continue

    for i in range(0, len(chunk), MAX_MESSAGES):
        final_chunks.append(
            chunk[i:i + MAX_MESSAGES]
        )

chunks = final_chunks

chunk_data = []

for i, chunk in enumerate(chunks):

    text = "\n".join(
        f"[{msg['timestamp']}] {msg['text']}"
        for msg in chunk
    )

    chunk_data.append({
        "id": str(i),
        "start": chunk[0]["timestamp"],
        "end": chunk[-1]["timestamp"],
        "message_count": len(chunk),
        "text": text
    })



with open("chunks.json", "w", encoding="utf-8") as f:
    json.dump(chunk_data, f, indent=2, ensure_ascii=False)


sizes = [chunk["message_count"] for chunk in chunk_data]

print(f"Messages: {len(cleaned)}")
print(f"Chunks: {len(chunk_data)}")
print(f"Average chunk size: {sum(sizes)/len(sizes):.2f}")
print(f"Largest chunk: {max(sizes)}")
print(f"Smallest chunk: {min(sizes)}")


print("\nFirst Chunk Preview:")
print("-" * 50)
print(chunk_data[0]["text"][:500])