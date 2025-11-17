import json
import chromadb
from sentence_transformers import SentenceTransformer

print("Loading model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Loading chunks...")
with open("data/chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

print("Creating ChromaDB...")
client = chromadb.PersistentClient(path="./discord_db")

collection = client.get_or_create_collection(
    name="discord_messages"
)

for i, chunk in enumerate(chunks):

    embedding = model.encode(chunk["text"]).tolist()

    collection.add(
        ids=[chunk["id"]],
        documents=[chunk["text"]],
        embeddings=[embedding],
        metadatas=[{
            "start": chunk["start"],
            "end": chunk["end"],
            "message_count": chunk["message_count"]
        }]
    )

    if i % 100 == 0:
        print(f"{i}/{len(chunks)}")

print("Done!")