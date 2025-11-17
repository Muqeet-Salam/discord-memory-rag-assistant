import os
import chromadb
import requests
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from collections import Counter
import hashlib

# ----------------------------
# LOAD ENV
# ----------------------------
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

gemini_model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")

gemini_url = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{gemini_model}:generateContent"
)

# ----------------------------
# EMBEDDING MODEL
# ----------------------------
print("Loading embedding model...")
embed_model = SentenceTransformer("BAAI/bge-small-en-v1.5")

# ----------------------------
# CHROMADB
# ----------------------------
print("Connecting to ChromaDB...")
chroma_client = chromadb.PersistentClient(path="./discord_db")
collection = chroma_client.get_collection("discord_messages")

print("Ready!")


# ----------------------------
# DEDUP UTILITY
# ----------------------------
def deduplicate(docs):
    seen = set()
    unique = []

    for doc in docs:
        key = hashlib.md5(doc.encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            unique.append(doc)

    return unique


# ----------------------------
# RETRIEVAL (IMPROVED)
# ----------------------------
def retrieve_context(question: str, max_results: int = 10):
    query_embedding = embed_model.encode(question).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=20,  # increased pool for better filtering
    )

    docs = results.get("documents", [[]])[0]
    docs = [d.strip() for d in docs if d and d.strip()]
    docs = deduplicate(docs)
    docs = docs[:max_results]

    context = "\n".join(f"[{i+1}] {doc}" for i, doc in enumerate(docs))
    return context, docs


# ----------------------------
# MODE DETECTION (FACT vs INFERENCE)
# ----------------------------
def detect_mode(question: str) -> str:
    q = question.lower()

    if any(word in q for word in ["what do i like", "my preferences", "what are my interests"]):
        return "inference"

    return "fact"


# ----------------------------
# CONFIDENCE ESTIMATION
# ----------------------------
def estimate_confidence(docs):
    if len(docs) >= 7:
        return "HIGH"
    elif len(docs) >= 4:
        return "MEDIUM"
    return "LOW"


# ----------------------------
# PROMPT BUILDER (STRONGER)
# ----------------------------
def build_prompt(question: str, context: str, mode: str) -> str:

    mode_rule = ""

    if mode == "fact":
        mode_rule = """
MODE: FACT RECALL
- Only answer if information is explicitly present in messages
- Do NOT infer or summarize personality traits
"""
    else:
        mode_rule = """
MODE: INFERENCE (STRICT)
- You may summarize patterns ONLY if at least 2 messages support them
- If weak evidence exists, say: "Insufficient evidence in chat history"
"""

    return f"""
You are a strict Discord memory assistant.

{mode_rule}

GLOBAL RULES:
- Use ONLY provided chat history
- Never hallucinate
- Keep answer 1–3 sentences
- Cite sources like [1], [2]
- If unsure, say "No clear memory found"

Chat History:
{context or "No relevant chat history found."}

Question:
{question}

Answer:
""".strip()


# ----------------------------
# GEMINI CALL
# ----------------------------
def generate_answer(prompt: str) -> str:
    response = requests.post(
        gemini_url,
        headers={
            "Content-Type": "application/json",
            "X-goog-api-key": api_key,
        },
        json={
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ]
        },
        timeout=60,
    )

    response.raise_for_status()
    payload = response.json()

    candidates = payload.get("candidates", [])
    if not candidates:
        return "No response from model."

    parts = candidates[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip()


# ----------------------------
# MAIN LOOP
# ----------------------------
while True:
    question = input("\nQuestion: ")

    if question.lower() in ["exit", "quit"]:
        break

    context, docs = retrieve_context(question)

    mode = detect_mode(question)
    confidence = estimate_confidence(docs)

    prompt = build_prompt(question, context, mode)

    try:
        answer = generate_answer(prompt)
    except Exception as exc:
        print("\nError:")
        print(exc)
        continue

    # ----------------------------
    # OUTPUT WITH CONFIDENCE
    # ----------------------------
    print("\nAnswer:")
    print(answer)

    print(f"\n[Confidence: {confidence} | Mode: {mode}]")