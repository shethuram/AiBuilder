import requests
from config import GROQ_API_URL, GROQ_API_KEY, MODEL

# ── Prompt ────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a helpful assistant. Answer the user's question about their billing issue."""

# ── Test Queries ──────────────────────────────────────────────
TEST_QUERIES = [
    {
        "label": "Late Fee Dispute",
        "query": "Why was I charged a late fee? I always pay on time."
    },
    {
        "label": "Refund Request",
        "query": "I signed up 3 days ago and haven't used the product at all. I'd like a full refund."
    },
    {
        "label": "Incorrect Charge",
        "query": "I'm on the Basic plan at $29/month but I was charged $99 this month. What's going on?"
    }
]

# ── API Call ──────────────────────────────────────────────────
def get_response(system_prompt: str, user_query: str) -> str:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_query}
        ],
        "max_tokens": 512,
        "temperature": 0.3
    }
    response = requests.post(GROQ_API_URL, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

# ── Main ──────────────────────────────────────────────────────
def main():
    print("=" * 65)
    print("  BASIC PROMPT — Original Unoptimized Version")
    print("=" * 65)
    print(f"\nSystem Prompt:\n{SYSTEM_PROMPT}\n")

    for item in TEST_QUERIES:
        print("-" * 65)
        print(f"Query Type : {item['label']}")
        print(f"Customer   : {item['query']}")
        print(f"\nBillaBot Response:")
        response = get_response(SYSTEM_PROMPT, item["query"])
        print(response)
        print()

if __name__ == "__main__":
    main()
