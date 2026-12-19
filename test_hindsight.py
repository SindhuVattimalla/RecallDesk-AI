
import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

client = Hindsight(
    base_url=os.getenv("HINDSIGHT_BASE_URL"),
    api_key=os.getenv("HINDSIGHT_API_KEY")
)

bank_id = os.getenv("HINDSIGHT_BANK_ID")

try:
    print("Connecting to Hindsight...")

    client.retain(
        bank_id=bank_id,
        content="Customer C001 reported a delayed order ORD1001. "
                "The customer prefers updates by email.",
        context="RecallDesk customer support demo"
    )

    print("Memory stored successfully!")

    result = client.recall(
        bank_id=bank_id,
        query="What issue did customer C001 report?"
    )

    print("\nRecalled memories:")
    for memory in result.results:
        print("-", memory.text)

except Exception as e:
    print("Error:", e)

finally:
    client.close()
