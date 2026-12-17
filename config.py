
import os
from dotenv import load_dotenv

load_dotenv()

HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY")
HINDSIGHT_BASE_URL = os.getenv(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.ai"
)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
HINDSIGHT_BANK_ID = os.getenv(
    "HINDSIGHT_BANK_ID",
    "recall-desk"
)

if not HINDSIGHT_API_KEY:
    raise ValueError("Missing HINDSIGHT_API_KEY in .env")

if not GROQ_API_KEY:
    raise ValueError("Missing GROQ_API_KEY in .env")
