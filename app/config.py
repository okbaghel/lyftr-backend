import os
from dotenv import load_dotenv

# It load the .env file 
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is required")

if not WEBHOOK_SECRET:
    raise RuntimeError("WEBHOOK_SECRET environment variable is required")
