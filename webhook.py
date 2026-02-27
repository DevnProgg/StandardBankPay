import hmac
import hashlib
import json
import requests
import threading
import time
from config import WEBHOOK_SECRET


def sign_payload(payload: bytes) -> str:
    sig = hmac.new(WEBHOOK_SECRET, payload, hashlib.sha256).hexdigest()
    return f"sha256={sig}"


def send_webhook(callback_url, payload: dict):
    def worker():
        time.sleep(30)  # simulate async delay
        body = json.dumps(payload).encode().__bytes__()
        signature = sign_payload(body)

        requests.post(
            callback_url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "X-SBP-Signature": signature
            },
            timeout=5
        )

    threading.Thread(target=worker).start()
