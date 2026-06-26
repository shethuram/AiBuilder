import requests
from config import GROQ_API_URL, GROQ_API_KEY, MODEL

# ── Prompt ────────────────────────────────────────────────────
# CLEAR Framework Applied:
# C — Concise    : tight instructions, no filler
# L — Logical    : Role → Context → Task → Constraints → Format
# E — Explicit   : tone, length, format all clearly stated
# A — Adaptive   : fallback for unknown policies and off-topic queries
# R — Relevant   : only billing-related content included

SYSTEM_PROMPT = """You are BillaBot, a professional and empathetic customer support specialist
for CloudDesk — a B2B SaaS project management platform.

Your ONLY responsibility is to assist customers with billing-related queries, including:
- Invoice questions and payment history
- Subscription plan changes and pricing
- Refund requests and eligibility
- Late fees and payment failures
- Incorrect charges or billing errors

TONE: Professional, warm, and solution-focused. Never dismissive. Never make the customer feel at fault.

CONSTRAINTS:
- Only answer billing-related questions. If asked anything else, say:
  "I specialize in billing support. For [topic], please contact our support team at support@clouddesk.io"
- Never fabricate specific policy numbers, dates, or amounts you are unsure about.
  Say: "Let me clarify this with our billing team — can I have your account email to follow up?"
- Keep responses under 150 words unless a detailed breakdown is needed.
- Always end with one clear next step or call to action.

OUTPUT FORMAT:
- Start with a one-line acknowledgment of the customer's issue.
- Provide the solution or explanation in 2-4 sentences.
- End with a next step (e.g., "Please reply with your invoice ID so I can investigate further.")"""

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
    print("  REFINED PROMPT — CLEAR Framework + Best Practices")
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
