
from groq import Groq
from config import GROQ_API_KEY
from memory_manager import recall_customer


groq_client = Groq(api_key=GROQ_API_KEY)


def generate_support_reply(customer_id: str, message: str) -> str:
    memories = recall_customer(
        customer_id,
        message
    )

    memory_context = "\n".join(memories)

    system_prompt = f"""
You are RecallDesk AI, a professional customer support agent.

Your responsibilities:
1. Be friendly, polite and empathetic.
2. Use previous customer memories when relevant.
3. Do not ask for information the customer has already provided.
4. Never invent order status, refunds or company policies.
5. If information is unavailable, ask the customer.
6. Suggest human support when an issue needs escalation.
7. Never reveal another customer's information.

Relevant customer memories:
{memory_context}

Use these memories carefully when answering.
"""

    completion = groq_client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ],
        temperature=0.4
    )

    reply = completion.choices[0].message.content
    if not reply:
        raise RuntimeError("The support model returned an empty reply.")
    return reply
