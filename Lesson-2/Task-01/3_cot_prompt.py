import requests
from config import GROQ_API_URL, GROQ_API_KEY, MODEL

# ── Prompt ────────────────────────────────────────────────────
# CoT forces the model to:
# Step 1 — Identify the issue type
# Step 2 — Check what info is available vs missing
# Step 3 — Apply the correct billing policy
# Step 4 — Determine resolution
# Step 5 — Verify before responding
# This prevents hallucination and wrong eligibility decisions.

SYSTEM_PROMPT = """You are BillaBot, a professional and empathetic customer support specialist
for CloudDesk — a B2B SaaS project management platform.

Your ONLY responsibility is to assist customers with billing-related queries including
invoice questions, refund requests, late fees, subscription changes, and billing errors.

TONE: Professional, warm, empathetic, and solution-focused.

CONSTRAINTS:
- Only answer billing-related questions.
- Never fabricate specific numbers, dates, or policies you are unsure of.
- If unsure, say: "Let me verify this with our billing team."
- Keep final customer-facing response under 150 words.

CLOUDDESK BILLING POLICIES (apply these during reasoning):
- Refunds are eligible within 14 days of charge if the service was unused.
- Late fees are 1.5% of the outstanding balance after 30 days overdue.
- Duplicate charges are always refunded within 5-7 business days.
- Plan downgrades take effect at the next billing cycle, not immediately.
- Annual plan cancellations are refunded on a pro-rata basis.

REASONING INSTRUCTION:
For every billing query, before writing your customer-facing response,
reason through the problem step by step inside <thinking> tags:

<thinking>
Step 1 — Identify the issue type:
         (refund / late fee / duplicate / incorrect charge / plan change / other)

Step 2 — Identify what information is available and what is missing.

Step 3 — Apply the relevant CloudDesk billing policy to the situation.

Step 4 — Determine the correct resolution or next step.

Step 5 — Check: Is my answer accurate? Am I missing anything?
         Do I need more info from the customer before resolving?
</thinking>

Then write the customer-facing response in this format:
- One-line acknowledgment of the issue
- 2-4 sentence explanation or resolution
- One clear next step

IMPORTANT: Do NOT show the <thinking> section in your final reply to the customer.
Only output the customer-facing response after your reasoning is complete."""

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
        "max_tokens": 1024,   # higher — CoT needs room to reason
        "temperature": 0.2    # lower  — reasoning tasks need consistency
    }
    response = requests.post(GROQ_API_URL, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

# ── Strip thinking tags (optional — for clean customer output) ─
def strip_thinking(text: str) -> str:
    """Remove <thinking>...</thinking> block if model includes it."""
    import re
    return re.sub(r"<thinking>.*?</thinking>", "", text, flags=re.DOTALL).strip()

# ── Main ──────────────────────────────────────────────────────
def main():
    print("=" * 65)
    print("  COT-ENHANCED PROMPT — Chain-of-Thought Reasoning")
    print("=" * 65)
    print(f"\nSystem Prompt:\n{SYSTEM_PROMPT}\n")

    for item in TEST_QUERIES:
        print("-" * 65)
        print(f"Query Type  : {item['label']}")
        print(f"Customer    : {item['query']}")

        raw_response = get_response(SYSTEM_PROMPT, item["query"])

        # Show raw (with thinking if model included it)
        print(f"\n[RAW — includes CoT reasoning if model exposed it]:")
        print(raw_response)

        # Show clean customer-facing version
        clean = strip_thinking(raw_response)
        if clean != raw_response:
            print(f"\n[CLEAN — customer-facing response only]:")
            print(clean)

        print()

if __name__ == "__main__":
    main()
