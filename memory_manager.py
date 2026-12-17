
from hindsight_client import Hindsight
from config import (
    HINDSIGHT_API_KEY,
    HINDSIGHT_BASE_URL,
    HINDSIGHT_BANK_ID
)

client = Hindsight(
    base_url=HINDSIGHT_BASE_URL,
    api_key=HINDSIGHT_API_KEY
)


def customer_bank(customer_id):
    # Each customer gets a separate memory bank.
    return f"{HINDSIGHT_BANK_ID}-{customer_id.lower()}"


def ensure_customer_bank(customer_id):
    bank_id = customer_bank(customer_id)

    try:
        client.get_bank(bank_id=bank_id)
    except Exception:
        client.create_bank(
            bank_id=bank_id,
            name=f"RecallDesk {customer_id}"
        )

    return bank_id


def remember_customer(customer_id, message, response):
    bank_id = ensure_customer_bank(customer_id)

    client.retain(
        bank_id=bank_id,
        content=(
            f"Customer message: {message}\n"
            f"Support response: {response}"
        ),
        context=f"RecallDesk interaction for {customer_id}"
    )


def recall_customer(customer_id, query):
    bank_id = ensure_customer_bank(customer_id)

    result = client.recall(
        bank_id=bank_id,
        query=query
    )

    return [
        memory.text for memory in result.results
    ]


def close_memory_client():
    client.close()
