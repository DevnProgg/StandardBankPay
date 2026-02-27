import os
import hmac
import hashlib
import dotenv

dotenv.load_dotenv()

API_KEY = os.getenv("API_KEY")
CLIENT_ID = os.getenv("CLIENT_ID")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

BASE_URL = "http://localhost:5050"
