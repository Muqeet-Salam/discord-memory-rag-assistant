import chromadb
from sentence_transformers import SentenceTransformer

print("Loading model...")

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

client = chromadb.PersistentClient(
    path="./discord_db"
)

collection = client.get_collection(
    "discord_messages"
)

while True:

    query = input("\nQuestion: ")

    query_embedding = model.encode(
        query
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=5
    )

    print("\nRESULTS\n")

    for i, doc in enumerate(
        results["documents"][0]
    ):
        print(f"Result {i+1}")
        print("-" * 40)
        print(doc[:1000])
        print()